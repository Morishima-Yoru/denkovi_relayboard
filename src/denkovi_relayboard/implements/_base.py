import logging
from contextlib import suppress
from typing import Generic, Optional, TypeVar, Union

from ..backends import FTD2XXBackend, PyFtdiBackend
from ..definitions.interfaces import IBackend, IDenkoviRelayBoard

_logger = logging.getLogger(__name__)

BackendT = TypeVar("BackendT", bound=IBackend)
BitBangBackendT = TypeVar(
    "BitBangBackendT",
    bound=Union[FTD2XXBackend, PyFtdiBackend],
)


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
        try:
            backend.open(
                device_address=self._device_address,
                serial_number=self._serial_number,
                timeout=self._timeout,
            )
            self._initialize_backend(backend)
        except Exception:
            try:
                backend.close()
            except Exception:
                _logger.exception("Failed to close backend after connection failure")
            raise
        self.backend = backend

    def _initialize_backend(self, backend: BackendT) -> None:
        pass

    def close(self) -> None:
        if self.backend is not None:
            self.backend.close()
            self.backend = None

    def __del__(self) -> None:
        with suppress(Exception):
            self.close()


class _BitBangRelayBoardBase(
    _DenkoviRelayBoardBase[BitBangBackendT],
    Generic[BitBangBackendT],
):
    FT_SYNCHRONOUS_BIT_BANG_MODE = 0x04
    BIT_MASK = 0xFF

    def _initialize_backend(self, backend: BitBangBackendT) -> None:
        backend.set_bit_mode(self.BIT_MASK, self.FT_SYNCHRONOUS_BIT_BANG_MODE)
