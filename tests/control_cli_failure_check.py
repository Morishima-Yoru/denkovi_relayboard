import importlib.util
import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock, patch

package = ModuleType("denkovi_relayboard")
package.create_relay_board = None
sys.modules["denkovi_relayboard"] = package
control_path = Path(__file__).resolve().parents[1] / "src" / "denkovi_relayboard" / "cli" / "control.py"
control_spec = importlib.util.spec_from_file_location("control", control_path)
control = importlib.util.module_from_spec(control_spec)
control_spec.loader.exec_module(control)


def check_failure(relay_args, failing_method):
    board = Mock()
    getattr(board, failing_method).side_effect = RuntimeError("relay operation failed")
    argv = [
        "control_denkovi",
        "--board", "test",
        "--backend", "test",
        "--serial_number", "test",
    ] + relay_args
    output = StringIO()

    with patch.object(control, "create_relay_board", return_value=board), patch.object(sys, "argv", argv):
        try:
            with redirect_stdout(output):
                control.main()
        except SystemExit as error:
            assert error.code == 1
        else:
            raise AssertionError("CLI returned success after relay failure")

    assert "relay operation failed" in output.getvalue()
    board.close.assert_called_once_with()


if __name__ == "__main__":
    check_failure([], "set_all_states_off")
    check_failure(["--relay", "1"], "set_clear_state")
