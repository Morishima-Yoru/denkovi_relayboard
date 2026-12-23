from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import ModuleType
from typing import List
import io
import sys
import unittest
from unittest.mock import patch


CONTROL_PATH = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "denkovi_relayboard"
    / "cli"
    / "control.py"
)


def _load_control_module() -> ModuleType:
    package = ModuleType("denkovi_relayboard")
    setattr(package, "create_relay_board", None)
    with patch.dict(sys.modules, {"denkovi_relayboard": package}):
        spec = spec_from_file_location("control_cli_under_test", CONTROL_PATH)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load control CLI from {CONTROL_PATH}")
        module = module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


control = _load_control_module()


class FakeBoard:
    def __init__(self, fail_serial: bool = False) -> None:
        self.calls: List[str] = []
        self.fail_serial = fail_serial

    def connect(self) -> None:
        self.calls.append("connect")

    def get_serial_number(self) -> str:
        self.calls.append("get_serial_number")
        if self.fail_serial:
            raise RuntimeError("serial lookup failed")
        return "fake-serial"

    def set_all_states_off(self) -> None:
        self.calls.append("set_all_states_off")

    def close(self) -> None:
        self.calls.append("close")


class ControlCliTests(unittest.TestCase):
    def invoke_cli(self, board: FakeBoard) -> None:
        arguments = [
            "control_denkovi",
            "--board",
            "denkovi_8ch",
            "--backend",
            "ftd2xx",
            "--serial_number",
            "fake-serial",
        ]
        with patch.object(sys, "argv", arguments):
            with patch.object(control, "create_relay_board", return_value=board):
                with redirect_stdout(io.StringIO()):
                    control.main()

    def test_connects_before_reading_serial_and_closes(self) -> None:
        board = FakeBoard()

        self.invoke_cli(board)

        self.assertEqual(
            board.calls,
            ["connect", "get_serial_number", "set_all_states_off", "close"],
        )

    def test_closes_board_when_serial_lookup_fails(self) -> None:
        board = FakeBoard(fail_serial=True)

        with self.assertRaises(SystemExit) as error:
            self.invoke_cli(board)

        self.assertEqual(error.exception.code, 1)
        self.assertEqual(board.calls, ["connect", "get_serial_number", "close"])


if __name__ == "__main__":
    unittest.main()
