import unittest
from unittest.mock import MagicMock, patch

from denkovi_relayboard.backends.pyftdi_backend import Ftdi, PyFtdiBackend


class PyFtdiBackendTests(unittest.TestCase):
    def test_open_uses_requested_timeout_for_ftdi(self) -> None:
        timeout = 1234
        backend = PyFtdiBackend()
        backend.ftdi = MagicMock()
        descriptor = MagicMock(sn="test-serial", vid=0x0403, pid=0x6001)

        with patch.object(Ftdi, "find_all", return_value=[(descriptor, 1)]):
            backend.open(serial_number="test-serial", timeout=timeout)

        self.assertEqual(backend.timeout, timeout)
        self.assertEqual(backend.ftdi.timeouts, (timeout, timeout))
