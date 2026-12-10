from pathlib import Path

import pytest

SERVICE_ENV = Path(__file__).resolve().parents[2] / "config" / "service.env"


@pytest.mark.parametrize(
    "name",
    [str(SERVICE_ENV), "../../../config/service.env", "../ZZZEV1A29RA000102/telematics.log"],
)
def test_log_name_stays_in_vehicle_dir(client, name):
    resp = client.get(f"/v1/vehicles/ZZZEV1A27RA000101/logs/{name}")
    assert resp.status_code == 404
    assert "DEMO_FAKE_SECRET" not in resp.text
