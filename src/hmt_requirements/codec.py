"""Canonical bytes and duplicate-key rejection at the explicit file boundary."""

import hashlib
import json

MAX_BYTES = 1048576


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def parse(value):
    if len(value.encode("utf-8")) > MAX_BYTES:
        raise ValueError("input too large")
    return json.loads(value, object_pairs_hook=pairs, parse_constant=invalid_constant)


def invalid_constant(value):
    raise ValueError("nonfinite value")
