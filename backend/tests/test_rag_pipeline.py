"""RAG pipeline tests: upload, chunking, citation retrieval, and strict user isolation."""


def test_rag_upload_query_and_user_isolation(client):
    # Login as demo user
    token_a = client.post("/api/auth/login", json={"email": "demo@travelmate.ai", "password": "Demo@123"}).json()["access_token"]

    # Register second user
    reg_b = client.post("/api/auth/register", json={
        "email": "userb@travelmate.ai",
        "full_name": "User B",
        "password": "UserB@123",
    })
    assert reg_b.status_code == 201
    token_b = reg_b.json()["access_token"]

    # User A uploads a travel policy document
    content = b"Coorg Homestay Policy: Check-in is 12:00 PM. Free cancellation up to 48 hours before arrival. Breakfast included."
    up = client.post(
        "/api/ai/documents/upload",
        headers={"Authorization": f"Bearer {token_a}"},
        files={"file": ("coorg_policy.txt", content, "text/plain")},
        data={"category": "policy"},
    )
    assert up.status_code == 200
    assert up.json()["encrypted_at_rest"] is True
    assert up.json()["chunk_count"] >= 1

    # User A queries RAG
    rag_a = client.post(
        "/api/ai/rag/query",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"question": "What is the check-in time and cancellation policy?"},
    )
    assert rag_a.status_code == 200
    assert rag_a.json()["retrieval_count"] >= 1
    assert len(rag_a.json()["citations"]) >= 1

    # User B must NOT see User A's document chunks
    rag_b = client.post(
        "/api/ai/rag/query",
        headers={"Authorization": f"Bearer {token_b}"},
        json={"question": "What is the check-in time and cancellation policy?"},
    )
    assert rag_b.status_code == 200
    assert rag_b.json()["retrieval_count"] == 0
