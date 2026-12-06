#!/usr/bin/env python3
"""Interactive remote keypad & macro sender for Lava A1 over /dev/ttyUSB0."""

import sys
import serial

from scripts.lava_serial import BAUD, KEYPAD_LAYOUT, PORT, press_key, wake_phone


def send_sequence(sequence: str, wake: bool = True, port: str = PORT, baud: int = BAUD) -> None:
    """Wake the phone (if requested) and send each key in `sequence`."""
    with serial.Serial(port, baud, timeout=0.2) as ser:
        if wake:
            wake_phone(ser)
        for token in sequence:
            resp = press_key(ser, token, delay=0.2)
            print(f"{token} -> {resp}")


def interactive_remote(port: str = PORT, baud: int = BAUD) -> None:
    """Interactive prompt for pressing Lava A1 keys or named aliases."""
    print("Mapped aliases:", ", ".join(f"{name}={code}" for name, code in KEYPAD_LAYOUT.items()))
    print("Enter a key/alias (e.g. menu, up, [, ^, 123) or 'q' to quit.")

    with serial.Serial(port, baud, timeout=0.2) as ser:
        wake_phone(ser)
        while True:
            raw = input("key> ").strip()
            if not raw or raw.lower() in {"q", "quit", "exit"}:
                break
            seq = KEYPAD_LAYOUT.get(raw.lower(), raw)
            for ch in seq:
                try:
                    print(f"{ch} -> {press_key(ser, ch, delay=0.2)}")
                except RuntimeError as exc:
                    print(f"Error: {exc}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        send_sequence(KEYPAD_LAYOUT.get(arg.lower(), arg))
    else:
        interactive_remote()
