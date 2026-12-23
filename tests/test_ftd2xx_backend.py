import unittest
from types import SimpleNamespace
from typing import Tuple, cast
from unittest.mock import MagicMock, patch

from typing_extensions import Final

from denkovi_relayboard.backends.ftd2xx_backend import FTD2XXBackend


_BACKEND_MODULE: Final[str] = "denkovi_relayboard.backends.ftd2xx_backend"


def _ftdi_devices(*serial_numbers: str) -> Tuple[SimpleNamespace, ...]:
    return tuple(SimpleNamespace(serial_number=number) for number in serial_numbers)


def _port_info(device: str, serial_number: str) -> SimpleNamespace:
    return SimpleNamespace(device=device, serial_number=serial_number)


class FTD2XXSerialLookupTests(unittest.TestCase):
    def _make_backend(self, *serial_numbers: str) -> Tuple[FTD2XXBackend, MagicMock]:
        with patch(_BACKEND_MODULE + ".PyFTD2XXWrapper") as wrapper_factory:
            backend = FTD2XXBackend()

        wrapper = cast(MagicMock, backend.wrapper)
        wrapper.get_devices_info.return_value = _ftdi_devices(*serial_numbers)
        return backend, wrapper

    def test_serial_to_port_prefers_exact_natural_a(self) -> None:
        backend, wrapper = self._make_backend("SERIALA")
        ports = [
            _port_info("COM-SUFFIX", "SERIALAA"),
            _port_info("COM-EXACT", "SERIALA"),
        ]
        with patch(_BACKEND_MODULE + ".sys", SimpleNamespace(platform="win32")):
            with patch(_BACKEND_MODULE + ".serial.tools.list_ports.comports", return_value=ports):
                backend.open(serial_number="SERIALA")

        self.assertEqual("COM-EXACT", backend.port)
        wrapper.ft_open_by_serial_number.assert_called_once_with("SERIALA")

    def test_serial_to_port_preserves_real_trailing_character_on_non_windows(self) -> None:
        backend, wrapper = self._make_backend("SERIALZ")
        ports = [_port_info("/dev/ttyUSB0", "SERIALZ")]
        with patch(_BACKEND_MODULE + ".sys", SimpleNamespace(platform="linux")):
            with patch(_BACKEND_MODULE + ".serial.tools.list_ports.comports", return_value=ports):
                backend.open(serial_number="SERIALZ")

        self.assertEqual("/dev/ttyUSB0", backend.port)
        wrapper.ft_open_by_serial_number.assert_called_once_with("SERIALZ")

    def test_serial_to_port_accepts_verified_windows_a_suffix(self) -> None:
        backend, wrapper = self._make_backend("SERIAL")
        ports = [_port_info("COM1", "SERIALA")]
        with patch(_BACKEND_MODULE + ".sys", SimpleNamespace(platform="win32")):
            with patch(_BACKEND_MODULE + ".serial.tools.list_ports.comports", return_value=ports):
                backend.open(serial_number="SERIAL")

        self.assertEqual("COM1", backend.port)
        wrapper.ft_open_by_serial_number.assert_called_once_with("SERIAL")

    def test_serial_to_port_does_not_strip_unrecognized_suffix(self) -> None:
        backend, _ = self._make_backend("SERIAL")
        ports = [_port_info("COM1", "SERIALZ")]
        with patch(_BACKEND_MODULE + ".sys", SimpleNamespace(platform="win32")):
            with patch(_BACKEND_MODULE + ".serial.tools.list_ports.comports", return_value=ports):
                backend.open(serial_number="SERIAL")

        self.assertIsNone(backend.port)

    def test_port_to_serial_prefers_exact_natural_a(self) -> None:
        backend, wrapper = self._make_backend("SERIAL", "SERIALA")
        ports = [_port_info("COM1", "SERIALA")]
        with patch(_BACKEND_MODULE + ".sys", SimpleNamespace(platform="win32")):
            with patch(_BACKEND_MODULE + ".serial.tools.list_ports.comports", return_value=ports):
                backend.open(device_address="COM1")

        self.assertEqual("SERIALA", backend.serial_number)
        wrapper.ft_open_by_serial_number.assert_called_once_with("SERIALA")

    def test_port_to_serial_accepts_verified_windows_a_suffix(self) -> None:
        backend, wrapper = self._make_backend("SERIAL")
        ports = [_port_info("COM1", "SERIALA")]
        with patch(_BACKEND_MODULE + ".sys", SimpleNamespace(platform="win32")):
            with patch(_BACKEND_MODULE + ".serial.tools.list_ports.comports", return_value=ports):
                backend.open(device_address="COM1")

        self.assertEqual("SERIAL", backend.serial_number)
        wrapper.ft_open_by_serial_number.assert_called_once_with("SERIAL")

    def test_non_windows_port_lookup_preserves_full_serial(self) -> None:
        backend, wrapper = self._make_backend("SERIAL")
        ports = [_port_info("/dev/ttyUSB0", "SERIAL")]
        with patch(_BACKEND_MODULE + ".sys", SimpleNamespace(platform="linux")):
            with patch(_BACKEND_MODULE + ".serial.tools.list_ports.comports", return_value=ports):
                backend.open(device_address="/dev/ttyUSB0")

        self.assertEqual("SERIAL", backend.serial_number)
        wrapper.ft_open_by_serial_number.assert_called_once_with("SERIAL")

    def test_non_windows_port_lookup_does_not_assume_a_suffix(self) -> None:
        backend, wrapper = self._make_backend("SERIAL")
        ports = [_port_info("COM1", "SERIALA")]
        with patch(_BACKEND_MODULE + ".sys", SimpleNamespace(platform="linux")):
            with patch(_BACKEND_MODULE + ".serial.tools.list_ports.comports", return_value=ports):
                with self.assertRaises(ValueError):
                    backend.open(device_address="COM1")

        wrapper.ft_open_by_serial_number.assert_not_called()

    def test_open_by_port_preserves_natural_trailing_character(self) -> None:
        backend, wrapper = self._make_backend("SERIALZ")
        ports = [_port_info("COM1", "SERIALZ")]
        with patch(_BACKEND_MODULE + ".sys", SimpleNamespace(platform="linux")):
            with patch(_BACKEND_MODULE + ".serial.tools.list_ports.comports", return_value=ports):
                backend._open_by_port("COM1")

        wrapper.ft_open_by_serial_number.assert_called_once_with("SERIALZ")


if __name__ == "__main__":
    unittest.main()
