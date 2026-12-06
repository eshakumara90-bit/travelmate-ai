# TravelMate AI – Advanced Edition: Project Planning & Architecture

## 1. Project Overview
**TravelMate AI – Advanced Edition** is an end-to-end, AI-powered intelligent travel planning, personalization, and management platform. It unifies **Machine Learning** (recommendations, budget prediction, NLP sentiment, anomaly detection), **Generative AI & Autonomous AI Agents** (multi-step tool-calling planning, itinerary modification, multilingual chat), **Retrieval-Augmented Generation (RAG)** (user-scoped encrypted document Q&A with citations), **Real-Time APIs** (Open-Meteo weather, OpenStreetMap routing), and **Full-Stack Engineering** (FastAPI, SQLAlchemy/PostgreSQL, React, Tailwind CSS, Docker).

## 2. Real-World Problem Statement
Modern travellers face fragmented workflows across 6–10 disconnected apps:
- Searching destinations manually without personalized budget/weather/interest matching.
- Building day-by-day schedules without route optimization or realistic travel-time/cost estimates.
- Struggling to track group expenses, split costs, and detect budget overruns in real time.
- Digging through scattered PDFs (flight tickets, hotel policies, travel brochures) for critical details.
- Lacking real-time weather fallback plans or local emergency/safety information in unfamiliar cities.

## 3. Proposed Solution
A single, cohesive **Personal Intelligent Travel Manager** that:
1. Recommends destinations and hotels using trained Scikit-learn ML models (KNN, Cosine Similarity, K-Means, Content-Based Filtering).
2. Predicts trip budgets across 7 categories using Random Forest / Gradient Boosting trained on historical trip data.
3. Plans and optimizes multi-day itineraries with an **Autonomous AI Travel Agent** using controlled backend tools and user approval before saving.
4. Answers questions from user-uploaded travel PDFs/DOCX/TXT via a **secure, citation-backed RAG pipeline**.
5. Manages live weather alerts, route optimization, OCR expense receipts, group voting/splitting, encrypted travel documents, multilingual support (EN, KN, HI, TA, TE), and analytics.

## 4. Target Users
- **Solo & Budget Travellers**: Optimize trips within strict budgets (e.g., ₹8,000 weekend getaway).
- **Families & Group Travellers**: Collaborative voting, shared itineraries, and expense splitting.
- **Frequent/Business Travellers**: Encrypted document vault, RAG policy lookup, and expense reports.
- **Platform Administrators**: Moderate reviews, monitor API/ML health, and manage destination catalogs.

## 5. Functional & Non-Functional Requirements
### Functional Requirements (18 Modules)
1. **Intelligent Destination Recommendation Engine** (KNN, K-Means, Cosine Similarity, Hybrid ranking)
2. **AI-Powered Complete Trip Planner** (Multi-day, time/budget/distance-aware, dynamic regeneration)
3. **Intelligent Budget Prediction System** (Random Forest vs Linear vs Gradient Boosting, 7 categories)
4. **Smart Hotel & Accommodation Recommendation** (Content-based ranking + NLP review sentiment)
5. **Transportation Intelligence** (Bus/Train/Flight comparison by cost, duration, convenience)
6. **RAG-Based Travel Knowledge Assistant** (PDF/DOCX/TXT upload, chunking, hybrid retrieval, citations)
7. **Autonomous AI Travel Agent** (Multi-step tool-calling: search, weather, route, budget check, approval)
8. **AI Travel Chatbot** (Context-aware conversation history, multilingual, voice input, tool calling)
9. **Real-Time Weather Intelligence** (Open-Meteo live forecast + rain-aware alternative activities)
10. **Intelligent Route Optimization** (OSRM/Haversine nearest-neighbor TSP + interactive Leaflet maps)
11. **Travel Safety Assistant** (Emergency contacts, nearby hospitals/pharmacies, safety advisories)
12. **Travel Analytics Dashboard** (Real DB metrics: trips, expenses, budget vs actual, trends)
13. **Collaborative Trip Planning** (Group trips, member invites, destination voting, expense splitting)
14. **Smart Travel Expense Manager** (ML auto-categorization, Isolation Forest anomaly detection, receipt OCR)
15. **Travel Document Management** (Fernet-encrypted storage, checklist, expiry alerts, RAG search)
16. **Multilingual AI Travel Assistant** (English, Kannada, Hindi, Tamil, Telugu)
17. **Notifications & Smart Alerts** (Weather, budget overrun, itinerary, document expiry alerts)
18. **Admin & Data Management Dashboard** (User/destination/review moderation, ML & API monitoring)

### Non-Functional Requirements
- **Security**: Argon2 password hashing, JWT bearer auth, RBAC (`user`/`admin`), Fernet encryption for sensitive documents, user-scoped RAG isolation, prompt-injection sanitization, sliding-window rate limiting.
- **Reliability & Transparency**: Strict distinction between live API data (`data_source: "live"`) and curated/estimated data (`data_source: "sample"` / `"estimated"`).
- **Performance**: Indexed relational schema, pre-trained serialized `.joblib` models loaded at startup, response caching for external APIs.
- **Maintainability**: Modular FastAPI routers, service layer separation, Pydantic v2 validation, automated Pytest suite.

## 6. System Architecture

```mermaid
flowchart TB
    User["User (Web / Mobile Browser)"] --> React["React + Tailwind CSS SPA"]
    React -->|REST + JWT| API["FastAPI Backend + Rate Limiter + RBAC"]
    API --> DB["PostgreSQL / SQLite (SQLAlchemy ORM - 20 Tables)"]
    API --> ML["ML Engine (KNN, K-Means, RF, Sentiment, Isolation Forest)"]
    API --> AI["AI & RAG Engine (Autonomous Agent, Chatbot, Hybrid RAG)"]
    API --> Ext["External APIs (Open-Meteo Weather, OpenStreetMap OSRM/Nominatim)"]
    API --> Sec["Security & Docs (Fernet Vault, OCR Parser, Alert Scheduler)"]
```

## 7. Data Flow Diagram (Autonomous Agent & Trip Planning)

```mermaid
sequenceDiagram
    participant U as User
    participant A as Autonomous AI Agent
    participant T as Controlled Backend Tools
    participant W as Weather & Maps API
    participant DB as Database
    U->>A: "Plan 3-day trip from Bengaluru to Coorg within ₹8,000"
    A->>T: parse_intent() & search_destination("Coorg")
    T->>DB: Fetch destination, attractions, hotels, transport
    A->>W: get_weather("Coorg") & calculate_route()
    A->>T: estimate_budget(days=3, travelers=1, transport, hotel, food)
    T-->>A: Total ₹7,450 (Within ₹8,000 budget)
    A-->>U: Present draft itinerary + cost breakdown (Pending Approval)
    U->>A: Approve plan
    A->>DB: Persist Trip, Itineraries, Activities
```

## 8. Database Architecture (20 Relational Tables)
`Users`, `UserPreferences`, `Destinations`, `Attractions`, `Trips`, `Itineraries`, `Activities`, `Expenses`, `Accommodations`, `TransportOptions`, `Reviews`, `Documents`, `DocumentChunks`, `ChatHistory`, `Recommendations`, `GroupTrips`, `GroupMembers`, `Notifications`, `Bookings`, `SavedPlaces`.

## 9. ML, RAG & Security Architectures
- **ML Pipeline**: Curated datasets → Cleaning & Feature Engineering → Train/Test Split → Algorithm Comparison (Linear vs Random Forest vs Gradient Boosting) → `.joblib` Serialization + Metrics JSON → FastAPI Inference with Cold-Start Fallbacks.
- **RAG Pipeline**: Upload (PDF/DOCX/TXT, size/type validated) → Prompt-Injection Sanitizer → Overlapping Chunking → TF-IDF + Token Hybrid Embeddings → User-Scoped Vector Search + Cosine Reranking → Grounded Answer with Document Citations.
- **Security**: Argon2id password hashing, HS256 JWT with expiration, RBAC decorator, Fernet symmetric encryption for stored document bytes, strict `user_id` ownership checks on every query.

## 10. 20-Phase Development Roadmap
1. Requirement Analysis & Planning → 2. System & DB Architecture → 3. Core FastAPI & Security → 4. Database Models & Seed Data → 5. ML Training & Evaluation Pipeline → 6. Destination & Hotel/Transport APIs → 7. Trip Planner & Route Optimization → 8. Budget Prediction & Expense Manager (OCR + Anomaly) → 9. RAG Document Pipeline → 10. Autonomous AI Agent & Multilingual Chatbot → 11. Weather & Safety Intelligence → 12. Collaborative Group Trips → 13. Analytics & Notifications → 14. Admin Dashboard → 15. React + Tailwind Frontend → 16. Automated Testing (Pytest) → 17. Docker & Cloud Deployment → 18. GitHub Documentation → 19. Verification → 20. Placement & Interview Prep.
