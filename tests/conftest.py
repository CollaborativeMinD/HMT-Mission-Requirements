import json

import pytest

from hmt_requirements.contract import Contract
from hmt_requirements.example import example


@pytest.fixture
def raw():
    return example()


@pytest.fixture
def contract(raw):
    return load(raw)


def load(raw):
    return Contract.model_validate_json(json.dumps(raw))


def prop(raw, id_, key, value):
    node = next(n for n in raw["nodes"] if n["id"] == id_)
    node["properties"] = [p for p in node["properties"] if p["name"] != key]
    if value is not None:
        node["properties"].append({"name": key, "value": value})
    return node
