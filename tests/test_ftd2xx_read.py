import ctypes as ct
import unittest

from denkovi_relayboard.ftd2xx_python.core import PyFTD2XXWrapper


class PyFTD2XXReadTests(unittest.TestCase):
    def test_read_uses_sized_buffer_and_returns_only_bytes_read(self) -> None:
        requested_size = ct.sizeof(ct.c_void_p) + 8
        payload = bytes(range(requested_size - 3))
        wrapper = PyFTD2XXWrapper.__new__(PyFTD2XXWrapper)
        wrapper._handle = ct.c_void_p(1)

        def mock_ft_read(
            handle: ct.c_void_p,
            buffer: ct.Array,
            size: ct.c_uint32,
            bytes_read: ct.POINTER(ct.c_uint32),
        ) -> int:
            self.assertEqual(handle.value, 1)
            self.assertEqual(size.value, requested_size)
            self.assertIsInstance(buffer, ct.Array)
            self.assertEqual(ct.sizeof(buffer), requested_size)
            self.assertGreater(len(payload), ct.sizeof(ct.c_void_p))
            ct.memmove(ct.addressof(buffer), payload, len(payload))
            bytes_read.contents.value = len(payload)
            return 0

        wrapper._PyFTD2XXWrapper__FT_Read = mock_ft_read

        self.assertEqual(wrapper.read(requested_size), payload)
        wrapper._handle = None


if __name__ == "__main__":
    unittest.main()
