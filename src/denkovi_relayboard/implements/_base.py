from contextlib import suppress
from typing import Generic, Optional, TypeVar

from ..definitions.interfaces import IBackend, IDenkoviRelayBoard

BackendT = TypeVar("BackendT", bound=IBackend)


class _DenkoviRelayBoardBase(IDenkoviRelayBoard, Generic[BackendT]):
    def __init__(
        self,
        backend: BackendT,
        device_address: Optional[str] = None,
        serial_number: Optional[str] = None,
        timeout: int = 5000,
    ) -> None:
        self._backend_inst = backend
        self._device_address = device_address
        self._serial_number = serial_number
        self._timeout = timeout
        self.backend: Optional[BackendT] = None

    def connect(self) -> None:
        if self.backend is not None:
            raise RuntimeError("Backend is already connected")
        backend = self._backend_inst
        self.backend = backend
        backend.open(
            device_address=self._device_address,
            serial_number=self._serial_number,
            timeout=self._timeout,
        )

    def close(self) -> None:
        if self.backend is not None:
            self.backend.close()
            self.backend = None

    def __del__(self) -> None:
        with suppress(Exception):
            self.close()
