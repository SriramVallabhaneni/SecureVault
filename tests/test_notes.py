def test_create_note(auth_client):
    resp = auth_client.post("/notes/", json={
        "title": "Secret",
        "content": "My secret"
    })

    assert resp.status_code == 201
    assert resp.json()["title"] == "Secret"


def test_get_notes(auth_client):
    auth_client.post("/notes/", json={
        "title": "Note 1",
        "content": "..."
    })
    auth_client.post("/notes/", json={
        "title": "Note 2",
        "content": "..."
    })

    resp = auth_client.get("/notes/")

    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_notes_require_auth(client):
    resp = client.get("/notes/")
    assert resp.status_code == 401


def test_idor_protection(client):
    client.post("/auth/register", json={
        "email": "a@b.com",
        "password": "pass123"
    })
    resp = client.post("/auth/login", data={
        "username": "a@b.com",
        "password": "pass123"
    })
    client.headers.update({"Authorization": f"Bearer {resp.json()['access_token']}"})

    note_resp = client.post("/notes/", json={
        "title": "Private",
        "content": "Secret"
    })
    note_id = note_resp.json()["id"]

    client.headers.pop("Authorization", None)

    client.post("/auth/register", json={
        "email": "b@c.com",
        "password": "pass123"
    })
    resp = client.post("/auth/login", data={
        "username": "b@c.com",
        "password": "pass123"
    })
    client.headers.update({"Authorization": f"Bearer {resp.json()['access_token']}"})

    resp = client.get(f"/notes/{note_id}")
    assert resp.status_code == 404