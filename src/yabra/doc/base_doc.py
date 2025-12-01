import abc
from typing import Any, Never, assert_never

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
