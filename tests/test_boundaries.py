import copy

from conftest import load

from hmt_requirements.study import evaluate


def test_maximum_trade_space(raw):
    study = raw["trade_study"]
    for index in range(4, 12):
        value = copy.deepcopy(study["candidates"][0])
        value["id"] = "C_extra" + str(index)
        study["candidates"].append(value)
    for index in range(2, 16):
        value = copy.deepcopy(study["criteria"][0])
        value["id"] = "K_extra" + str(index)
        study["criteria"].append(value)
    for index in range(1, 32):
        value = copy.deepcopy(raw["sources"][0])
        value["id"] = "S_extra" + str(index)
        raw["sources"].append(value)
        study["source_refs"].append(value["id"])
    study["cells"] = []
    result = evaluate(load(raw))
    assert len(result["cells"]) == 192
    assert result["supported_cells"] == 0
