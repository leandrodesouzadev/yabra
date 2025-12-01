import string

import pytest

from yabra.doc.cpf import CPF, CPFSpecification
from yabra.doc.exc import InvalidDocumentError


@pytest.mark.parametrize(
    "params",
    [
        {"doc": "33429493331", "expected": "33429493331"},
        {"doc": "334.294.933-31", "expected": "33429493331"},
        {"doc": 334_294_933_31, "expected": "33429493331"},
        {"doc": b"33429493331", "expected": "33429493331"},
        {"doc": b"334.294.933-31", "expected": "33429493331"},
    ],
)
def test_cpf_validated_value_when_valid_cpf(params: dict[str, str]) -> None:
    cpf_obj = CPF(params["doc"])
    primitive = cpf_obj.validated_value()
    assert primitive == params["expected"]


@pytest.mark.parametrize(
    "params",
    [
        {"doc": None, "violation": "INVALID_TYPE"},
        {"doc": float(), "violation": "INVALID_TYPE"},
        {"doc": object(), "violation": "INVALID_TYPE"},
        {"doc": "", "violation": "INVALID_VALUE"},
        {"doc": "not-a-document", "violation": "INVALID_VALUE"},
        {"doc": "293.033.487-xx", "violation": "INVALID_LENGTH"},
        {"doc": "293033487xx", "violation": "INVALID_LENGTH"},
        {"doc": "293033487", "violation": "INVALID_LENGTH"},
        {"doc": "40432544000100", "violation": "INVALID_LENGTH"},
        {"doc": "334.294.933-30", "violation": "INVALID_CHECK_DIGIT"},
        {"doc": "33429493330", "violation": "INVALID_CHECK_DIGIT"},
    ],
)
def test_cpf_validated_value_when_invalid_cpf(params: dict[str, str]) -> None:
    cpf_obj = CPF(params["doc"])
    with pytest.raises(InvalidDocumentError) as exc_info:
        cpf_obj.validated_value()

    assert exc_info.value.result["violation"] == params["violation"]


@pytest.mark.parametrize("doc", [digit * 11 for digit in string.digits])
def test_cpf_repeated_digits(doc: str) -> None:
    # first test the default behavior, repeated digits not allowed
    assert CPF.spec.REPEATED_DIGITS_ALLOWED is False
    with pytest.raises(InvalidDocumentError) as exc_info:
        CPF(doc).validated_value()

    assert (
        exc_info.value.result["message"]
        == "Documento inválido: Documento com números repetidos não é permitido"
    )

    # Now test when a custom spec is set, allowing repeated digits
    class CustomCPFSpec(CPFSpecification):
        REPEATED_DIGITS_ALLOWED = True

    class CustomCPF(CPF):
        spec = CustomCPFSpec

    CustomCPF(doc).validated_value()
