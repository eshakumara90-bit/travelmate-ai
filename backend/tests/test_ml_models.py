"""Machine Learning models verification tests."""
from backend.app.ml.predictor import ml_service


def test_ml_models_loaded_and_metrics_valid():
    ml_service.ensure_loaded()
    assert "budget_prediction" in ml_service.metrics
    r2 = ml_service.metrics["budget_prediction"]["comparison"]["random_forest"]["r2_score"]
    assert r2 > 0.85


def test_budget_prediction_output_structure():
    pred = ml_service.predict_budget(
        days=3, num_travelers=2, distance_km=280.0,
        travel_style="nature", transport_mode="bus", accommodation_type="homestay",
    )
    assert pred["predicted_total_inr"] > 1500
    assert len(pred["category_breakdown_inr"]) == 7


def test_sentiment_and_expense_categorizer_and_anomaly():
    sent = ml_service.analyze_sentiment("Amazing waterfall views and super clean homestay!")
    assert sent["label"] == "positive"

    cat = ml_service.categorize_expense("KSRTC Volvo bus ticket to Madikeri")
    assert cat == "transportation"

    anomaly = ml_service.detect_expense_anomaly(amount_inr=9500.0, trip_budget_inr=10000.0)
    assert anomaly["is_anomaly"] is True
