"""Price rounding utility — round to nearest R5."""

import math


def round_to_r5(amount: float) -> int:
    """Round an amount to the nearest R5."""
    return int(math.ceil(amount / 5.0)) * 5
