#!/usr/bin/env python3
"""Wake the Lava A1, enter a phone number, and press Call ('S') over /dev/ttyUSB0."""

import sys
import serial

from scripts.lava_serial import BAUD, KEYPAD_LAYOUT, PORT, press_key
from scripts.type_number import DEFAULT_NUMBER, enter_number


def make_call(number: str, port: str = PORT, baud: int = BAUD) -> None:
    """Enter `number` using the type_number flow, then press key 'S' to call."""
    cleaned = number.strip()
    if not cleaned:
        raise ValueError("Phone number cannot be empty")

    with serial.Serial(port, baud, timeout=0.2) as ser:
        enter_number(ser, cleaned)
        resp = press_key(ser, KEYPAD_LAYOUT["call"], delay=0.2)
        print(f"call ({KEYPAD_LAYOUT['call']}) -> {resp}")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_NUMBER
    make_call(target)
