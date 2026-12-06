from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"


def test_healthz(client):
    assert client.get("/healthz").json() == {"status": "ok"}


def test_upload_and_fetch_capture(client):
    resp = client.post("/v1/captures", content=(FIXTURES / "capture_basic.yaml").read_bytes())
    assert resp.status_code == 201
    capture = resp.json()
    assert capture["vin"] == "ZZZEV1A27RA000101"
    assert capture["dtcs"] == ["P0A80", "P0AA6"]
    assert client.get(f"/v1/captures/{capture['id']}").json()["signals"]["cell_delta_mv"] == 41
    listed = client.get("/v1/vehicles/ZZZEV1A27RA000101/captures").json()["captures"]
    assert [c["id"] for c in listed] == [capture["id"]]


def test_uploader_credentials_are_redacted(client):
    resp = client.post("/v1/captures", content=(FIXTURES / "capture_with_uploader_creds.yaml").read_bytes())
    assert resp.status_code == 201
    uploader = resp.json()["signals"]["uploader"]
    assert uploader["access_key_id"] == "[redacted]"
    assert uploader["secret_access_key"] == "[redacted]"
    assert uploader["bucket"] == "diag-captures-staging"


def test_rejects_invalid_manifest(client):
    assert client.post("/v1/captures", content=b"vin: NOPE\necu: BMS\ncaptured_at: x\n").status_code == 422
    assert client.post("/v1/captures", content=b"- just\n- a list\n").status_code == 422


def test_unknown_capture_is_404(client):
    assert client.get("/v1/captures/9999").status_code == 404


def test_dtc_lookup(client):
    assert client.get("/v1/dtc/p0a80").json()["system"] == "hv-battery"
    assert client.get("/v1/dtc/P9999").status_code == 404
