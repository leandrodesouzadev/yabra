from typing import Any

import pytest

from yabra.doc.cnpj import CNPJ
from yabra.doc.exc import InvalidDocumentError


@pytest.mark.parametrize(
    "params",
    [
        {"doc": "83.612.243/0001-08", "expected": "83612243000108"},
        {"doc": "83612243000108", "expected": "83612243000108"},
        {"doc": 83_612_243_0001_08, "expected": "83612243000108"},
        {"doc": b"83612243000108", "expected": "83612243000108"},
        {"doc": b"83.612.243/0001-08", "expected": "83612243000108"},
        {"doc": "12.ABC.345/01DE-35", "expected": "12ABC34501DE35"},
        {"doc": b"12.ABC.345/01DE-35", "expected": "12ABC34501DE35"},
        {"doc": "12ABC34501DE35", "expected": "12ABC34501DE35"},
        {"doc": b"12ABC34501DE35", "expected": "12ABC34501DE35"},
    ],
)
def test_cnpj_validated_value_when_valid_cnpj(params: dict[str, Any]) -> None:
    value = CNPJ(params["doc"]).validated_value()
    assert value == params["expected"]


@pytest.mark.parametrize(
    "params",
    [
        {"doc": None, "violation": "INVALID_TYPE"},
        {"doc": float(), "violation": "INVALID_TYPE"},
        {"doc": object(), "violation": "INVALID_TYPE"},
        {"doc": "", "violation": "INVALID_VALUE"},
        {"doc": "@@@#@$$%$%^", "violation": "INVALID_VALUE"},
        {"doc": "not-a-document", "violation": "INVALID_LENGTH"},
        {"doc": "83.612.243/0001-xx", "violation": "INVALID_CHECK_DIGIT"},
        {"doc": "836122430001xx", "violation": "INVALID_CHECK_DIGIT"},
        {"doc": "83612243", "violation": "INVALID_LENGTH"},
        {"doc": "33429493331", "violation": "INVALID_LENGTH"},  # Valid CPF, but not a CNPJ
        {"doc": "334.294.933-31", "violation": "INVALID_LENGTH"},  # Valid CPF, but not a CNPJ
        {"doc": "83.612.243/0001-99", "violation": "INVALID_CHECK_DIGIT"},
        {"doc": "83612243000199", "violation": "INVALID_CHECK_DIGIT"},
    ],
)
def test_cnpj_validated_value_when_invalid_cnpj(params: dict[str, Any]) -> None:
    with pytest.raises(InvalidDocumentError) as exc_info:
        CNPJ(params["doc"]).validated_value()

    assert exc_info.value.result["violation"] == params["violation"]
