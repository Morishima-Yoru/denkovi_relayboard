import unittest
from unittest.mock import Mock

from denkovi_relayboard.implements.denkovi_4ch import (
    DenkoviRelayBoard4ChFT422,
    DenkoviRelayBoard4ChMCP2200,
)
from denkovi_relayboard.implements.denkovi_8ch import DenkoviRelayBoard8Ch
from denkovi_relayboard.implements.denkovi_16ch import DenkoviRelayBoard16Ch


class BoardConnectionFailureTests(unittest.TestCase):
    def test_open_failure_can_be_closed_safely_and_retried(self) -> None:
        board_types = (
            DenkoviRelayBoard4ChMCP2200,
            DenkoviRelayBoard4ChFT422,
            DenkoviRelayBoard8Ch,
            DenkoviRelayBoard16Ch,
        )
        for board_type in board_types:
            with self.subTest(board=board_type.__name__):
                backend = Mock()
                open_error = ValueError("open failed")
                backend.open.side_effect = (open_error, None)
                backend.close.side_effect = (RuntimeError("close failed"), None)
                board = board_type(backend)

                with self.assertLogs(level="ERROR"):
                    with self.assertRaises(ValueError) as error:
                        board.connect()

                self.assertIs(error.exception, open_error)
                self.assertIsNone(board.backend)
                board.close()
                backend.close.assert_called_once_with()

                board.connect()
                self.assertIs(board.backend, backend)
                board.close()
                self.assertIsNone(board.backend)
                self.assertEqual(backend.close.call_count, 2)

    def test_bit_mode_failure_is_cleaned_up_and_can_be_retried(self) -> None:
        board_types = (DenkoviRelayBoard4ChFT422, DenkoviRelayBoard8Ch)
        for board_type in board_types:
            with self.subTest(board=board_type.__name__):
                backend = Mock()
                bit_mode_error = RuntimeError("set bit mode failed")
                backend.set_bit_mode.side_effect = (bit_mode_error, None)
                board = board_type(backend)

                with self.assertRaises(RuntimeError) as error:
                    board.connect()

                self.assertIs(error.exception, bit_mode_error)
                self.assertIsNone(board.backend)
                backend.close.assert_called_once_with()
                board.close()
                self.assertEqual(backend.close.call_count, 1)

                board.connect()
                self.assertIs(board.backend, backend)
                board.close()
                self.assertEqual(backend.close.call_count, 2)


if __name__ == "__main__":
    unittest.main()
