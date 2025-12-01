import re
from typing import Any

from yabra.doc import types
from yabra.doc.base_doc import BaseDoc


class CPFSpec:
    MAX_LENGTH = 11
    DIGITS_RE = re.compile(r"\D")
    REPEATED_DIGITS_ALLOWED = False

    @staticmethod
    def parse_raw_value(value: Any) -> str | None:
        if isinstance(value, str):
            return value
        if isinstance(value, bytes):
            return value.decode()
        if isinstance(value, int):
            return str(value)
        return None

    @staticmethod
    def calculate_next_digit(digits: list[int]) -> int:
        n_of_digits = len(digits)
        assert n_of_digits in (9, 10), f"Expected 9 or 10 digits string, got: {n_of_digits}"

        weights = range(n_of_digits + 1, 1, -1)
        digits_sum = sum(value * weight for value, weight in zip(digits, weights, strict=True))
        remainder = digits_sum % 11
        return 0 if remainder <= 1 else (11 - remainder)


class CPF(BaseDoc):
    spec = CPFSpec

    def perform_validation(self) -> types.PerformValidationResult:
        value = self.spec.parse_raw_value(self.raw_value)
        if value is None:
            return {
                "ok": False,
                "violation": "INVALID_TYPE",
                "message": f"Tipo {type(self.raw_value).__name__!r} não suportado",
                "extra": {
                    "type": type(self.raw_value).__name__,
                    "raw": repr(self.raw_value),
                },
            }
        digits = self.spec.DIGITS_RE.sub("", value)
        if not digits:
            return {
                "ok": False,
                "violation": "INVALID_VALUE",
                "message": "Documento não possui nenhum dígito (0-9)",
                "extra": {"value": value, "raw": repr(self.raw_value)},
            }
        if len(digits) != self.spec.MAX_LENGTH:
            return {
                "ok": False,
                "violation": "INVALID_LENGTH",
                "message": f"Número de dígitos inválido, esperavam-se {self.spec.MAX_LENGTH} dígitos",
                "extra": {
                    "expected_length": self.spec.MAX_LENGTH,
                    "length": len(digits),
                },
            }

        digits_values_to_check: list[int] = [int(d) for d in digits[:9]]
        if not self.spec.REPEATED_DIGITS_ALLOWED and len(set(digits_values_to_check)) == 1:
            return {
                "ok": False,
                "violation": "INVALID_VALUE",
                "message": "CPF com números repetidos não são permitidos",
                "extra": {"value": digits},
            }
        digits_values_to_check.append(self.spec.calculate_next_digit(digits_values_to_check))
        digits_values_to_check.append(self.spec.calculate_next_digit(digits_values_to_check))
        assert len(digits_values_to_check) == self.spec.MAX_LENGTH

        calculated_cpf = "".join(str(d) for d in digits_values_to_check)
        if calculated_cpf != digits:
            return {
                "ok": False,
                "violation": "INVALID_CHECK_DIGIT",
                "message": "CPF inválido",
                "extra": {"calculated": calculated_cpf, "received": digits},
            }
        return {"ok": True, "value": digits}
