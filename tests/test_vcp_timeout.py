import unittest
from unittest.mock import patch

from denkovi_relayboard.backends.vcp_backend import VCPBackend


class VCPBackendTimeoutTests(unittest.TestCase):
    def test_open_converts_milliseconds_to_pyserial_seconds(self) -> None:
        timeout_cases = (
            ({}, 5000, 5.0),
            ({"timeout": None}, None, None),
            ({"timeout": 0}, 0, 0.0),
            ({"timeout": 1750}, 1750, 1.75),
        )
        with patch(
            "denkovi_relayboard.backends.vcp_backend.serial.tools.list_ports.comports",
            return_value=[],
        ), patch("denkovi_relayboard.backends.vcp_backend.serial.Serial") as serial_constructor:
            serial_constructor.return_value.is_open = True

            for kwargs, expected_ms, expected_seconds in timeout_cases:
                with self.subTest(timeout=kwargs):
                    backend = VCPBackend()
                    backend.open(device_address="COM1", **kwargs)
                    self.assertEqual(serial_constructor.call_args[1]["timeout"], expected_seconds)
                    self.assertEqual(backend.timeout, expected_ms)


if __name__ == "__main__":
    unittest.main()
