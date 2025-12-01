import re
from collections.abc import Iterable

from yabra.doc.base_doc import DocumentSpecification, Mod11CheckDigitDoc


class CPFSpecification(DocumentSpecification):
    MAX_LENGTH = 11
    NUM_OF_CHECK_DIGITS = 2
    VALID_DIGITS_RE = re.compile(r"\D")

    @staticmethod
    def digit_value_for_check_digit(digit: str) -> int:
        return int(digit)

    @staticmethod
    def digit_weights_iterable(n_of_current_digits: int) -> Iterable[int]:
        return range(n_of_current_digits + 1, 1, -1)


class CPF(Mod11CheckDigitDoc):
    spec = CPFSpecification
