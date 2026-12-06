"""ML Model Loader and Inference Service with cold-start handling."""
import json
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from .train_models import ARTIFACTS_DIR, train_all_models


class MLService:
    """Singleton-style wrapper around serialized Scikit-learn models."""

    def __init__(self):
        self._loaded = False
        self.budget_model = None
        self.sentiment_model = None
        self.expense_classifier = None
        self.anomaly_model = None
        self.dest_bundle = None
        self.metrics: Dict[str, Any] = {}

    def ensure_loaded(self) -> None:
        if self._loaded:
            return
        required = [
            ARTIFACTS_DIR / "budget_best_model.joblib",
            ARTIFACTS_DIR / "sentiment_model.joblib",
            ARTIFACTS_DIR / "expense_classifier.joblib",
            ARTIFACTS_DIR / "expense_anomaly_iforest.joblib",
            ARTIFACTS_DIR / "destination_ml.joblib",
            ARTIFACTS_DIR / "metrics.json",
        ]
        if not all(p.exists() for p in required):
            train_all_models()

        self.budget_model = joblib.load(ARTIFACTS_DIR / "budget_best_model.joblib")
        self.sentiment_model = joblib.load(ARTIFACTS_DIR / "sentiment_model.joblib")
        self.expense_classifier = joblib.load(ARTIFACTS_DIR / "expense_classifier.joblib")
        self.anomaly_model = joblib.load(ARTIFACTS_DIR / "expense_anomaly_iforest.joblib")
        self.dest_bundle = joblib.load(ARTIFACTS_DIR / "destination_ml.joblib")
        with open(ARTIFACTS_DIR / "metrics.json", "r", encoding="utf-8") as f:
            self.metrics = json.load(f)
        self._loaded = True

    def _dest_to_vector(self, d: Any) -> np.ndarray:
        climate = (d.climate or "pleasant").lower()
        return np.array([
            float(d.avg_daily_cost_inr),
            float(d.safety_score),
            float(d.popularity_score),
            float(d.ideal_days),
            1.0 if climate == "cool" else 0.0,
            1.0 if climate == "warm" else 0.0,
            1.0 if climate == "cold" else 0.0,
            1.0 if climate == "tropical" else 0.0,
        ], dtype=float)

    def recommend_destinations(
        self,
        destinations: List[Any],
        budget_inr: float,
        days: int,
        preferred_category: str,
        preferred_climate: str,
        travel_party: str,
        algorithm: str = "hybrid",
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """Recommend destinations using KNN, Cosine Similarity, K-Means, or Hybrid ranking."""
        self.ensure_loaded()
        if not destinations:
            return []

        scaler = self.dest_bundle["scaler"]
        kmeans = self.dest_bundle["kmeans"]

        daily_budget = max(500.0, budget_inr / max(1, days))
        clim = preferred_climate.lower()
        query_vec = np.array([[
            min(daily_budget, 4500.0),
            4.6,
            4.7,
            float(days),
            1.0 if clim == "cool" else 0.0,
            1.0 if clim == "warm" else 0.0,
            1.0 if clim == "cold" else 0.0,
            1.0 if clim == "tropical" else 0.0,
        ]], dtype=float)
        query_scaled = scaler.transform(query_vec)

        dest_matrix = np.vstack([self._dest_to_vector(d) for d in destinations])
        dest_scaled = scaler.transform(dest_matrix)

        cos_scores = cosine_similarity(query_scaled, dest_scaled)[0]
        euclid_dists = np.linalg.norm(dest_scaled - query_scaled, axis=1)
        knn_scores = 1.0 / (1.0 + euclid_dists)
        cluster_ids = kmeans.predict(dest_scaled)
        query_cluster = int(kmeans.predict(query_scaled)[0])

        results = []
        for idx, d in enumerate(destinations):
            cat_bonus = 0.25 if d.category.lower() == preferred_category.lower() else 0.0
            party_bonus = 0.0
            if travel_party == "family" and d.family_friendly:
                party_bonus = 0.12
            elif travel_party == "solo" and d.solo_friendly:
                party_bonus = 0.12

            est_total = d.avg_daily_cost_inr * days
            affordability_bonus = 0.20 if est_total <= budget_inr else -0.15
            cluster_bonus = 0.15 if int(cluster_ids[idx]) == query_cluster else 0.0

            if algorithm == "knn":
                score = float(knn_scores[idx])
            elif algorithm == "cosine":
                score = float((cos_scores[idx] + 1.0) / 2.0)
            elif algorithm == "kmeans":
                score = float(0.6 * cluster_bonus + 0.4 * knn_scores[idx])
            else:  # hybrid
                score = float(
                    0.35 * knn_scores[idx]
                    + 0.25 * ((cos_scores[idx] + 1.0) / 2.0)
                    + cat_bonus
                    + party_bonus
                    + affordability_bonus
                    + cluster_bonus
                )

            normalized_pct = round(min(99.0, max(35.0, score * 85.0)), 1)
            results.append({
                "destination": d,
                "match_score": normalized_pct,
                "cluster_id": int(cluster_ids[idx]),
                "algorithm": algorithm,
                "estimated_trip_cost_inr": round(est_total, 2),
                "within_budget": est_total <= budget_inr,
                "reason": (
                    f"{'Within budget' if est_total <= budget_inr else 'Slightly above budget'} • "
                    f"Category: {d.category} • Climate: {d.climate} • Cluster #{int(cluster_ids[idx])}"
                ),
            })

        results.sort(key=lambda x: x["match_score"], reverse=True)
        return results[:top_k]

    def similar_destinations(self, target: Any, all_destinations: List[Any], top_k: int = 3) -> List[Dict[str, Any]]:
        """Find similar destinations using Cosine Similarity on scaled feature vectors."""
        self.ensure_loaded()
        scaler = self.dest_bundle["scaler"]
        target_vec = scaler.transform(self._dest_to_vector(target).reshape(1, -1))
        others = [d for d in all_destinations if d.id != target.id]
        if not others:
            return []
        other_mat = scaler.transform(np.vstack([self._dest_to_vector(d) for d in others]))
        sims = cosine_similarity(target_vec, other_mat)[0]
        ranked = sorted(zip(others, sims), key=lambda x: x[1], reverse=True)[:top_k]
        return [{"id": d.id, "name": d.name, "category": d.category, "similarity": round(float(s), 3)} for d, s in ranked]

    def predict_budget(
        self,
        days: int,
        num_travelers: int,
        distance_km: float,
        travel_style: str,
        transport_mode: str,
        accommodation_type: str,
    ) -> Dict[str, Any]:
        """Predict total trip cost and 7-category breakdown using trained regression model."""
        self.ensure_loaded()
        row = pd.DataFrame([{
            "days": days,
            "num_travelers": num_travelers,
            "distance_km": distance_km,
            "travel_style": travel_style,
            "transport_mode": transport_mode,
            "accommodation_type": accommodation_type,
        }])
        predicted_total = float(max(1500.0, self.budget_model.predict(row)[0]))

        # Category allocation ratios
        breakdown = {
            "transportation": round(predicted_total * 0.24, 2),
            "accommodation": round(predicted_total * 0.34, 2),
            "food": round(predicted_total * 0.18, 2),
            "activities": round(predicted_total * 0.11, 2),
            "local_transport": round(predicted_total * 0.06, 2),
            "shopping": round(predicted_total * 0.04, 2),
            "emergency": round(predicted_total * 0.03, 2),
        }
        return {
            "predicted_total_inr": round(predicted_total, 2),
            "per_day_inr": round(predicted_total / max(1, days), 2),
            "per_person_inr": round(predicted_total / max(1, num_travelers), 2),
            "category_breakdown_inr": breakdown,
            "model_used": self.metrics.get("budget_prediction", {}).get("best_model", "random_forest"),
            "data_source": "ml_prediction",
        }

    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Predict sentiment label and confidence for a travel review."""
        self.ensure_loaded()
        probs = self.sentiment_model.predict_proba([text])[0]
        classes = list(self.sentiment_model.classes_)
        best_idx = int(np.argmax(probs))
        return {
            "label": classes[best_idx],
            "confidence": round(float(probs[best_idx]), 3),
        }

    def categorize_expense(self, title: str) -> str:
        """Predict expense category using trained TF-IDF classifier."""
        self.ensure_loaded()
        return str(self.expense_classifier.predict([title])[0])

    def detect_expense_anomaly(self, amount_inr: float, trip_budget_inr: float) -> Dict[str, Any]:
        """Detect unusual or outlier expenses using Isolation Forest + rule guard."""
        self.ensure_loaded()
        ratio = amount_inr / max(1.0, trip_budget_inr)
        pred = int(self.anomaly_model.predict(np.array([[amount_inr, ratio]]))[0])
        is_anomaly = pred == -1 or ratio > 0.65
        reason = None
        if is_anomaly:
            if ratio > 0.65:
                reason = f"Single expense consumes {round(ratio * 100, 1)}% of total trip budget."
            else:
                reason = "Isolation Forest flagged amount as an outlier compared to typical travel expenses."
        return {"is_anomaly": bool(is_anomaly), "reason": reason}


ml_service = MLService()
