# diag-ingest-svc

> **Fictional service.** This repository is part of a security remediation demo. The company, vehicles, VINs (WMI `ZZZ`), people and secrets in it are all synthetic.

Ingests diagnostic capture manifests (YAML) uploaded by the vehicle telematics unit, stores them in SQLite, looks up DTC codes, and serves the raw diagnostic logs per vehicle.

Owner: Vehicle Diagnostics (`#vehicle-diagnostics`). Python 3.11, FastAPI, SQLite, pytest.

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/healthz` | Liveness |
| POST | `/v1/captures` | Upload a capture manifest (YAML body) |
| GET | `/v1/captures/{id}` | One capture |
| GET | `/v1/vehicles/{vin}/captures` | Captures for a vehicle |
| GET | `/v1/dtc/{code}` | DTC catalogue lookup |
| GET | `/v1/vehicles/{vin}/logs` | Diagnostic log files for a vehicle |
| GET | `/v1/vehicles/{vin}/logs/{name}` | Download one diagnostic log |

## Development

```sh
make run      # serves on :8083 (LOG_DIR, DB_PATH override); needs python3.11
make test
make lint
make docker
make sec-evidence   # security fix evidence, see security-remediation
```

```sh
curl -X POST --data-binary @tests/fixtures/capture_basic.yaml http://localhost:8083/v1/captures
curl http://localhost:8083/v1/vehicles/ZZZEV1A27RA000101/logs/can-bus.log
```
