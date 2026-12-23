import unittest
from types import SimpleNamespace
from unittest.mock import patch

from denkovi_relayboard.backends.vcp_backend import VCPBackend
from denkovi_relayboard.backends.vcp_backend import serial as pyserial


class VCPBackendSerialLookupTests(unittest.TestCase):
    def test_open_uses_case_insensitive_exact_serial_match(self) -> None:
        ports = [
            SimpleNamespace(device="COM1", serial_number="AB1234"),
            SimpleNamespace(device="COM2", serial_number="ab123"),
        ]
        with patch.object(
            pyserial.tools.list_ports, "comports", return_value=ports
        ), patch.object(pyserial, "Serial") as serial_constructor:
            serial_constructor.return_value.is_open = True
            backend = VCPBackend()
            backend.open(serial_number="AB123")

        self.assertEqual(backend.port, "COM2")
        serial_constructor.assert_called_once()

    def test_open_rejects_duplicate_exact_serials(self) -> None:
        ports = [
            SimpleNamespace(device="COM1", serial_number="AB123"),
            SimpleNamespace(device="COM2", serial_number="ab123"),
        ]
        with patch.object(
            pyserial.tools.list_ports, "comports", return_value=ports
        ), patch.object(pyserial, "Serial") as serial_constructor:
            with self.assertRaisesRegex(ValueError, "Multiple ports found"):
                VCPBackend().open(serial_number="AB123")

        serial_constructor.assert_not_called()

    def test_open_by_device_address_remains_port_based(self) -> None:
        ports = [
            SimpleNamespace(device="COM1", serial_number="AB123"),
            SimpleNamespace(device="COM2", serial_number="AB123"),
        ]
        with patch.object(
            pyserial.tools.list_ports, "comports", return_value=ports
        ), patch.object(pyserial, "Serial") as serial_constructor:
            serial_constructor.return_value.is_open = True
            backend = VCPBackend()
            backend.open(device_address="COM2")

        self.assertEqual(backend.port, "COM2")
        self.assertEqual(backend.get_serial_number(), "AB123")
        serial_constructor.assert_called_once()
