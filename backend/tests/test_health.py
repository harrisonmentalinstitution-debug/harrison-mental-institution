def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_root_notice(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "screening tools" in resp.json()["notice"].lower()
