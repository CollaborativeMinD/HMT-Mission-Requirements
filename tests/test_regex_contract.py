import json

import pytest
from conftest import load, prop

from hmt_requirements.codec import canonical, parse
from hmt_requirements.contract import Contract


@pytest.mark.parametrize("value", ["", "9bad", "two words", "x" * 65, "αnode", "bad/path"])
def test_id_boundary(raw, value):
    raw["project_id"] = value
    with pytest.raises(ValueError):
        load(raw)


@pytest.mark.parametrize("value", ["a", "A" + "x" * 63, "valid_2-name"])
def test_valid_id(raw, value):
    raw["project_id"] = value
    assert load(raw).project_id == value


@pytest.mark.parametrize("case", ["extra", "duplicate_id", "duplicate_property", "bad_property", "ref", "link", "duplicate_link", "facet", "time", "prefix", "wrong_type"])
def test_contract_rejections(raw, case):
    if case == "extra":
        raw["shell"] = "do not execute"
    if case == "duplicate_id":
        raw["sources"][0]["id"] = "R_accept"
    if case == "duplicate_property":
        raw["nodes"][0]["properties"].append(raw["nodes"][0]["properties"][0])
    if case == "bad_property":
        prop(raw, "R_accept", "command", "payload")
    if case == "ref":
        raw["nodes"][0]["source_refs"] = ["not_found"]
    if case == "link":
        raw["links"][0]["target"] = "not_found"
    if case == "duplicate_link":
        raw["links"].append(raw["links"][0])
    if case == "facet":
        raw["facets"].append(raw["facets"][0])
    if case == "time":
        raw["as_of"] = "2026-12-01T00:00:00"
    if case == "prefix":
        raw["project_id"] = "okay"
        raw["sources"][0]["id"] = "AUTO_reserved"
    if case == "wrong_type":
        raw["max_age_seconds"] = "5"
    with pytest.raises(ValueError):
        load(raw)


@pytest.mark.parametrize("text", ['{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}', '"' + "x" * 1048576 + '"'])
def test_file_json_boundary(text):
    with pytest.raises(ValueError):
        parse(text)


def test_schema_roundtrip(raw):
    import jsonschema
    jsonschema.validate(raw, Contract.model_json_schema())
    assert parse(canonical(raw)) == raw
    assert json.loads(load(raw).model_dump_json())["schema_version"] == "1.0"
