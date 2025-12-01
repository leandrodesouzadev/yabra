import itertools
import re
from typing import Any

from yabra.doc import types
from yabra.doc.base_doc import BaseDoc


class CNPJSpec:
    MAX_LENGTH = 14
    DIGITS_RE = re.compile(r"[^A-Za-z0-9]")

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
    def calculate_next_digit(digits: list[str]) -> int:
        n_of_digits = len(digits)
        assert n_of_digits in (12, 13), f"Expected 12 or 13 digits string, got: {n_of_digits}"

        # The weights starts from 2 and increase up to 9 (range), and start over (cycle).
        # The weight starts from right to left (reversed)
        weights = reversed(list(itertools.islice(itertools.cycle(range(2, 10)), n_of_digits)))
        digits_sum = sum(
            (ord(value.upper()) - 48) * weight
            for value, weight in zip(digits, weights, strict=True)
        )
        remainder = digits_sum % 11
        return 0 if remainder <= 1 else (11 - remainder)


class CNPJ(BaseDoc):
    spec = CNPJSpec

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
                "message": "Documento não possui nenhum dígito (A-Z/0-9)",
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
        digits_values_to_check = list(digits[:12])
        digits_values_to_check.append(str(self.spec.calculate_next_digit(digits_values_to_check)))
        digits_values_to_check.append(str(self.spec.calculate_next_digit(digits_values_to_check)))
        assert len(digits_values_to_check) == self.spec.MAX_LENGTH

        calculated_cnpj = "".join(digits_values_to_check)
        if calculated_cnpj != digits:
            return {
                "ok": False,
                "violation": "INVALID_CHECK_DIGIT",
                "message": "CNPJ inválido",
                "extra": {"calculated": calculated_cnpj, "received": digits},
            }
        return {"ok": True, "value": digits}
