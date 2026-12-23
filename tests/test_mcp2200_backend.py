from typing import List
from unittest import TestCase
from unittest.mock import patch

from denkovi_relayboard import hid
from denkovi_relayboard.backends.mcp2200_backend import MCP2200Backend


class MCP2200BackendReadTest(TestCase):
    """Regression checks for MCP2200 HID reads."""

    def test_read_without_size_uses_16_byte_frame(self) -> None:
        """Use the protocol frame length by default and preserve explicit sizes."""
        backend = MCP2200Backend()
        device = hid.Device.__new__(hid.Device)
        device._Device__dev = 1
        backend.hid_device = device
        read_sizes: List[int] = []

        def read_timeout(_device: object, _buffer: object, size: int, _timeout: int) -> int:
            read_sizes.append(size)
            return 0

        with patch.object(hid.hidapi, "hid_read_timeout", read_timeout):
            self.assertEqual(backend.read(), b"")
            self.assertEqual(backend.read(size=7), b"")

        self.assertEqual(read_sizes, [16, 7])
