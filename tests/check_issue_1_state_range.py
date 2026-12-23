from typing import List, Optional, cast

from denkovi_relayboard.backends import FTD2XXBackend, MCP2200Backend
from denkovi_relayboard.definitions.exceptions import DenkoviRelayBoardStateOverflowException
from denkovi_relayboard.definitions.interfaces import IDenkoviRelayBoard
from denkovi_relayboard.implements.denkovi_4ch import (
    DenkoviRelayBoard4ChFT422,
    DenkoviRelayBoard4ChMCP2200,
)


class _FakeMCP2200Backend:
    def __init__(self, state_byte: int) -> None:
        self.state_byte = state_byte
        self.writes: List[bytes] = []

    def write(self, data: bytes) -> None:
        self.writes.append(data)

    def read(self, size: Optional[int] = None) -> bytes:
        data = bytearray(16)
        data[10] = self.state_byte
        return bytes(data)

    def close(self) -> None:
        pass


class _FakeFTD2XXBackend:
    def __init__(self, state_byte: int) -> None:
        self.state_byte = state_byte
        self.writes: List[bytes] = []

    def get_bit_mode(self) -> int:
        return self.state_byte

    def write(self, data: bytes) -> None:
        self.writes.append(data)

    def close(self) -> None:
        pass


def _assert_state_overflow(board: IDenkoviRelayBoard, addr: int) -> None:
    try:
        board.get_state(addr)
    except DenkoviRelayBoardStateOverflowException:
        return
    raise AssertionError("get_state accepted invalid channel {}".format(addr))


def main() -> None:
    mcp_fake = _FakeMCP2200Backend(0b00001000)
    mcp_backend = cast(MCP2200Backend, mcp_fake)
    mcp_board = DenkoviRelayBoard4ChMCP2200(mcp_backend)
    mcp_board.backend = mcp_backend

    ftd_fake = _FakeFTD2XXBackend(0b10101000)
    ftd_backend = cast(FTD2XXBackend, ftd_fake)
    ftd_board = DenkoviRelayBoard4ChFT422(ftd_backend)
    ftd_board.backend = ftd_backend

    for board in (mcp_board, ftd_board):
        assert board.get_state(4) is True
        for addr in (0, 5):
            _assert_state_overflow(board, addr)

    ftd_states = ftd_board.get_all_states()
    assert len(ftd_states) == ftd_board.max_channel
    assert ftd_states == (False, False, False, True)
    ftd_board.set_state(False, 4)
    assert ftd_fake.writes[-1] == b"\xa0"


if __name__ == "__main__":
    main()
