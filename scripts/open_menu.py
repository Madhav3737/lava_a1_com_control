#!/usr/bin/env python3
"""Wake the Lava A1 with a random key, then open the Main Menu over /dev/ttyUSB0."""

import sys
import serial

from scripts.lava_serial import BAUD, KEYPAD_LAYOUT, PORT, press_key, wake_phone


def open_menu(key: str = KEYPAD_LAYOUT["left_softkey"], port: str = PORT, baud: int = BAUD) -> None:
    """Turn the screen on with a random key, then press the menu key."""
    with serial.Serial(port, baud, timeout=0.2) as ser:
        wake_phone(ser)
        resp = press_key(ser, key, delay=0.2)
        print(f"menu ({key}) -> {resp}")


if __name__ == "__main__":
    # Left Softkey "[" opens the Main Menu from idle; pass "M" to test Center/OK key.
    menu_key = sys.argv[1] if len(sys.argv) > 1 else KEYPAD_LAYOUT["left_softkey"]
    open_menu(menu_key)
