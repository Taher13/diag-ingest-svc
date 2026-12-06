import os

from fastapi import FastAPI, HTTPException, Request

from app import config, logs
from app.db import Database
from app.manifest import ManifestError, parse_manifest

MAX_MANIFEST_BYTES = 256 * 1024


def create_app(db_path: str | None = None) -> FastAPI:
    db_path = db_path or config.DB_PATH
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    db = Database(db_path)
    app = FastAPI(title="diag-ingest-svc", version="0.1.0")
    app.include_router(logs.router)

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.post("/v1/captures", status_code=201)
    async def upload_capture(request: Request):
        body = await request.body()
        if len(body) > MAX_MANIFEST_BYTES:
            raise HTTPException(status_code=413, detail="manifest too large")
        try:
            manifest = parse_manifest(body.decode("utf-8"))
        except (ManifestError, UnicodeDecodeError) as e:
            raise HTTPException(status_code=422, detail=str(e)) from e
        return db.add_capture(**manifest)

    @app.get("/v1/captures/{capture_id}")
    def get_capture(capture_id: int):
        capture = db.get_capture(capture_id)
        if capture is None:
            raise HTTPException(status_code=404, detail="capture not found")
        return capture

    @app.get("/v1/vehicles/{vin}/captures")
    def list_captures(vin: str):
        return {"vin": vin, "captures": db.list_captures(vin)}

    @app.get("/v1/dtc/{code}")
    def get_dtc(code: str):
        dtc = db.get_dtc(code.upper())
        if dtc is None:
            raise HTTPException(status_code=404, detail="unknown dtc")
        return dtc

    return app


app = create_app()
