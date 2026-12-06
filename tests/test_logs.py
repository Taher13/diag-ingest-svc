def test_list_logs(client):
    resp = client.get("/v1/vehicles/ZZZEV1A27RA000101/logs")
    assert resp.json() == {"vin": "ZZZEV1A27RA000101", "logs": ["can-bus.log", "telematics.log", "thermal.log"]}


def test_list_logs_unknown_vehicle(client):
    assert client.get("/v1/vehicles/ZZZEV1A20RA009999/logs").json()["logs"] == []
