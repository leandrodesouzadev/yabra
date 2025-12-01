from typing import Any

import pytest

from yabra.doc.cnpj import CNPJ, NumericCNPJSpecification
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
        {"doc": "12abc34501de35", "expected": "12ABC34501DE35"},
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


def test_cnpj_validated_value_when_using_legacy_specification() -> None:
    # assert that when using the legacy specification, a valid CNPJ is properly handled, but when trying to
    # validate a alpha-numeric CNPJ then it fails
    class LegacyCNPJ(CNPJ):
        spec = NumericCNPJSpecification

    doc = "83.612.243/0001-08"
    assert LegacyCNPJ(doc).validated_value() == "83612243000108"

    with pytest.raises(InvalidDocumentError) as exc_info:
        LegacyCNPJ("12.ABC.345/01DE-35").validated_value()

    assert exc_info.value.result["violation"] == "INVALID_LENGTH"


@pytest.mark.parametrize(
    "params",
    [
        {"doc": "83612243000108", "expected": "83.612.243/0001-08"},
        {"doc": "83.612.243/0001-08", "expected": "83.612.243/0001-08"},
    ],
)
def test_cnpj_masked_value(params: dict[str, str]) -> None:
    assert CNPJ(params["doc"]).masked_value() == params["expected"]


@pytest.mark.parametrize(
    "params",
    [
        {
            "doc": "83612243000108",
            "mask": None,  # The default mask (None is the default arg)
            "expected": "83.XXX.243/XXXX-08",
        },
        {
            "doc": "83612243000108",
            "mask": "",  # The default mask (Empty is considered default)
            "expected": "83.XXX.243/XXXX-08",
        },
        {
            "doc": "83612243000108",
            "mask": "XX.{1}.XXX/{3}-XX",  # A user provided mask with placeholders
            "expected": "XX.612.XXX/0001-XX",
        },
        {
            "doc": "83612243000108",
            "mask": "XX.XXX.XXX/XXXX-XX",  # A user provided mask with no placeholders
            "expected": "XX.XXX.XXX/XXXX-XX",
        },
        {
            "doc": "83612243000108",
            "mask": "{0}.@@@.XXX/{3}-@@",  # A user provided mask with different placeholders chars
            "expected": "83.@@@.XXX/0001-@@",
        },
    ],
)
def test_cnpj_filtered_value(params: dict[str, str]) -> None:
    assert CNPJ(params["doc"]).filtered_value(mask=params["mask"]) == params["expected"]
