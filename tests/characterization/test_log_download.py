def test_downloads_vehicle_log(client):
    resp = client.get("/v1/vehicles/ZZZEV1A27RA000101/logs/telematics.log")
    assert resp.status_code == 200
    assert "ZZZEV1A27RA000101" in resp.text


def test_missing_log_is_404(client):
    assert client.get("/v1/vehicles/ZZZEV1A27RA000101/logs/nope.log").status_code == 404


def test_lists_vehicle_logs(client):
    assert "telematics.log" in client.get("/v1/vehicles/ZZZEV1A27RA000101/logs").json()["logs"]
