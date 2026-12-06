#!/usr/bin/env python3
"""Wake the Lava A1 with a random key, then type a number over /dev/ttyUSB0."""

import sys
import serial

from scripts.lava_serial import BAUD, PORT, press_key, wake_phone

DEFAULT_NUMBER = "987654321"


def type_number(number: str, port: str = PORT, baud: int = BAUD) -> None:
    """Turn the screen on with a random key, then dial digits via AT+CKPD."""
    with serial.Serial(port, baud, timeout=0.2) as ser:
        wake_phone(ser)
        for ch in number:
            resp = press_key(ser, ch, delay=0.2)
            print(f"{ch} -> {resp}")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_NUMBER
    type_number(target)
