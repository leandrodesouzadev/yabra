import abc
import re
from collections.abc import Iterable
from typing import Any, Never, Protocol, assert_never

from yabra.doc import types
from yabra.doc.exc import InvalidDocumentError


class BaseDoc(abc.ABC):
    def __init__(self, value: Any) -> None:
        self.raw_value = value
        self._validated_value: str | None = None

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.raw_value!r})"

    def __str__(self) -> str:
        if self._validated_value is not None:
            return self._validated_value
        return self.validated_value()

    def validated_value(self) -> str:
        if self._validated_value is not None:
            return self._validated_value

        result = self.perform_validation()
        if result["ok"] is True:
            self._validated_value = result["value"]
            return self._validated_value
        self.raise_invalid_document_error(result)
        assert_never("`raise_invalid_document_error` didn't raised an exception")

    @abc.abstractmethod
    def perform_validation(self) -> types.PerformValidationResult: ...

    def raise_invalid_document_error(self, result: types.PerformValidationErrorResult) -> Never:
        raise InvalidDocumentError(result)

    @abc.abstractmethod
    def masked_value(self) -> str: ...

    @abc.abstractmethod
    def filtered_value(self, mask: str | None = None) -> str: ...


class DocumentSpecification(Protocol):
    MAX_LENGTH: int
    NUM_OF_CHECK_DIGITS: int
    VALID_DIGITS_RE: re.Pattern[str]
    REPEATED_DIGITS_ALLOWED: bool = False

    @staticmethod
    def digit_value_for_check_digit(digit: str) -> int: ...

    @staticmethod
    def digit_weights_iterable(n_of_current_digits: int) -> Iterable[int]: ...


class Mod11CheckDigitDoc(BaseDoc):
    spec: type[DocumentSpecification]

    def perform_validation(self) -> types.PerformValidationResult:
        value = self.parse_raw_value()
        if value is None:
            return {
                "ok": False,
                "violation": "INVALID_TYPE",
                "message": f"Documento inválido: Tipo {type(self.raw_value).__name__!r} não suportado",
                "extra": {
                    "type": type(self.raw_value).__name__,
                    "raw": repr(self.raw_value),
                },
            }
        digits = self.spec.VALID_DIGITS_RE.sub(repl="", string=value)
        if not digits:
            return {
                "ok": False,
                "violation": "INVALID_VALUE",
                "message": "Documento inválido: Nenhum dígito encontrado",
                "extra": {"value": value, "raw": repr(self.raw_value)},
            }
        if len(digits) != self.spec.MAX_LENGTH:
            return {
                "ok": False,
                "violation": "INVALID_LENGTH",
                "message": f"Documento inválido: Número de dígitos inválido, esperavam-se {self.spec.MAX_LENGTH} dígitos",
                "extra": {
                    "expected_length": self.spec.MAX_LENGTH,
                    "length": len(digits),
                },
            }

        if not self.spec.REPEATED_DIGITS_ALLOWED and len(set(digits)) == 1:
            return {
                "ok": False,
                "violation": "INVALID_VALUE",
                "message": "Documento inválido: Documento com números repetidos não é permitido",
                "extra": {"value": digits},
            }

        digits_to_check = digits[: -self.spec.NUM_OF_CHECK_DIGITS]
        for _ in range(self.spec.NUM_OF_CHECK_DIGITS):
            digits_to_check += self.calculate_next_check_digit(digits_to_check)

        assert len(digits_to_check) == self.spec.MAX_LENGTH
        if digits_to_check != digits:
            return {
                "ok": False,
                "violation": "INVALID_CHECK_DIGIT",
                "message": "Documento inválido: Os dígitos verificadores não coincidem",
                "extra": {"calculated": digits_to_check, "received": digits},
            }
        return {"ok": True, "value": digits.upper()}

    def parse_raw_value(self) -> str | None:
        if isinstance(self.raw_value, str):
            return self.raw_value
        if isinstance(self.raw_value, bytes):
            return self.raw_value.decode()
        if isinstance(self.raw_value, int):
            return str(self.raw_value)
        return None

    def calculate_next_check_digit(self, digits: str) -> str:
        weights = self.spec.digit_weights_iterable(len(digits))
        digits_sum = sum(
            self.spec.digit_value_for_check_digit(digit) * weight
            for digit, weight in zip(digits, weights, strict=True)
        )
        remainder = digits_sum % 11
        return "0" if remainder <= 1 else str(11 - remainder)
