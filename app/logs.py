import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app import config

router = APIRouter()


@router.get("/v1/vehicles/{vin}/logs")
def list_logs(vin: str):
    vehicle_dir = os.path.join(config.LOG_DIR, vin)
    if not os.path.isdir(vehicle_dir):
        return {"vin": vin, "logs": []}
    names = sorted(n for n in os.listdir(vehicle_dir) if os.path.isfile(os.path.join(vehicle_dir, n)))
    return {"vin": vin, "logs": names}


@router.get("/v1/vehicles/{vin}/logs/{name:path}")
def get_log(vin: str, name: str):
    root = os.path.realpath(config.LOG_DIR)
    vehicle_dir = os.path.realpath(os.path.join(root, vin))
    path = os.path.realpath(os.path.join(vehicle_dir, name))
    if (
        os.path.dirname(vehicle_dir) != root
        or os.path.commonpath([vehicle_dir, path]) != vehicle_dir
        or not os.path.isfile(path)
    ):
        raise HTTPException(status_code=404, detail="log not found")
    return FileResponse(path, media_type="text/plain; charset=utf-8", filename=os.path.basename(path))
