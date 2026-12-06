#!/usr/bin/env python3
"""Trigger Lava A1 factory LED (AT+ELED) and LCD (AT+ELCM) AT hooks."""

import sys
import serial

from scripts.lava_serial import BAUD, PORT, send_at


def run_led_hook(value: str | None = None, port: str = PORT, baud: int = BAUD) -> None:
    """Send AT+ELED or AT+ELED=<value> and print the response."""
    cmd = "AT+ELED" if value is None else f"AT+ELED={value}"
    with serial.Serial(port, baud, timeout=0.5) as ser:
        print(f"{cmd} -> {send_at(ser, cmd).replace(chr(13) + chr(10), ' | ')}")


def run_lcm_hook(value: str | None = None, port: str = PORT, baud: int = BAUD) -> None:
    """Send AT+ELCM or AT+ELCM=<value> and print the response."""
    cmd = "AT+ELCM" if value is None else f"AT+ELCM={value}"
    with serial.Serial(port, baud, timeout=0.5) as ser:
        print(f"{cmd} -> {send_at(ser, cmd).replace(chr(13) + chr(10), ' | ')}")


def interactive_factory_test(port: str = PORT, baud: int = BAUD) -> None:
    """Prompt user to test AT+ELED=0/1/2 and AT+ELCM while watching the handset."""
    print("Factory hooks: [1] AT+ELED=1  [2] AT+ELED=0  [3] AT+ELED=2  [4] AT+ELCM")
    choice = input("Select hook (Enter to run ELED=1 then ELED=0): ").strip()
    if choice == "1":
        run_led_hook("1", port, baud)
    elif choice == "2":
        run_led_hook("0", port, baud)
    elif choice == "3":
        run_led_hook("2", port, baud)
    elif choice == "4":
        run_lcm_hook(None, port, baud)
    else:
        run_led_hook("1", port, baud)
        run_led_hook("0", port, baud)


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "led":
        run_led_hook(sys.argv[2] if len(sys.argv) > 2 else None)
    elif len(sys.argv) >= 2 and sys.argv[1] == "lcm":
        run_lcm_hook(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        interactive_factory_test()
