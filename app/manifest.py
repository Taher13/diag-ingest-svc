"""Parsing of capture manifests uploaded by the vehicle telematics unit."""

import re

import yaml

VIN_RE = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")
DTC_RE = re.compile(r"^[PBCU][0-9A-F]{4}$")
REDACTED_KEYS = {"access_key_id", "secret_access_key", "session_token", "password"}


class ManifestError(ValueError):
    pass


def parse_manifest(text: str) -> dict:
    try:
        doc = yaml.full_load(text)
    except yaml.YAMLError as e:
        raise ManifestError(f"invalid yaml: {e}") from e
    if not isinstance(doc, dict):
        raise ManifestError("manifest must be a mapping")
    for key in ("vin", "ecu", "captured_at"):
        if key not in doc:
            raise ManifestError(f"missing field: {key}")
    if not VIN_RE.match(str(doc["vin"])):
        raise ManifestError("invalid vin")
    dtcs = [str(c) for c in doc.get("dtcs") or []]
    bad = [c for c in dtcs if not DTC_RE.match(c)]
    if bad:
        raise ManifestError(f"invalid dtc codes: {', '.join(bad)}")
    signals = doc.get("signals") or {}
    if not isinstance(signals, dict):
        raise ManifestError("signals must be a mapping")
    return {
        "vin": str(doc["vin"]),
        "ecu": str(doc["ecu"]),
        "captured_at": str(doc["captured_at"]),
        "signals": redact(signals),
        "dtcs": dtcs,
    }


def redact(value):
    if isinstance(value, dict):
        return {k: ("[redacted]" if k in REDACTED_KEYS else redact(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(v) for v in value]
    return value
