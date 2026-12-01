"""What was done at a dispensing cabinet."""

from enum import StrEnum


class CabinetAction(StrEnum):
    """What was done at a dispensing cabinet."""

    REMOVE = "remove"
    RETURN = "return"
    WASTE = "waste"
    CANCEL = "cancel"
