import jwt
import os
from db.connection import get_connection

def make_token(user_id=1):
    return jwt.encode({"sub": str(user_id)}, os.environ["JWT_SECRET"], algorithm="HS256")

def auth(user_id=1):
    return {"Authorization": f"Bearer {make_token(user_id)}"}

def test_rsvp_returns_201(client):
    response = client.post("/api/events/1/rsvp", headers=auth())
    assert response.status_code == 201

def test_event_not_found_404(client):
    response = client.post("/api/events/99/rsvp", headers=auth())
    assert response.status_code == 404

def test_user_has_already_rsvped_event_409(client):
    response = client.post("/api/events/1/rsvp", headers=auth())
    assert response.status_code == 409

def test_rsvp_without_token_returns_401(client):
    response = client.post("/api/events/1/rsvp")
    assert response.status_code == 401

def test_rsvp_when_event_at_capacity_returns_409(client, seed_db):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO venues (name, address, capacity) VALUES (%s, %s, %s) RETURNING venue_id",
        ("Test Venue", "Test Address", 1)
    )
    venue_id = cursor.fetchone()[0]
    
    cursor.execute(
        """INSERT INTO events (title, description, starts_at, ends_at, organiser_id, venue_id)
        VALUES (%s, %s, %s, %s, %s, %s) RETURNING event_id""",
        ("Test Event", "Test Description", "2026-01-01T10:00:00+00:00", "2026-01-01T12:00:00+00:00", 1, venue_id)
    )
    event_id = cursor.fetchone()[0]
    
    conn.commit()
    cursor.close()
    conn.close()
    
    response = client.post(f"/api/events/{event_id}/rsvp", headers=auth(user_id=2))
    assert response.status_code == 201
    
    response = client.post(f"/api/events/{event_id}/rsvp", headers=auth(user_id=3))
    assert response.status_code == 409
    assert response.json()["detail"] == "Event is at capacity"