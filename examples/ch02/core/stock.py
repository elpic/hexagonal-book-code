"""What the warehouse needs, written in the warehouse's words."""

# region: protocol
from typing import Protocol

class StockReader(Protocol):
    def stock(self, sku: str) -> tuple[int, int]: ...

def can_reserve(on_hand: int, reserved: int, qty: int) -> bool:
    return qty < on_hand - reserved
# endregion
