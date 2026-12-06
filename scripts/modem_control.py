#!/usr/bin/env python3
"""Inspect and control Lava A1 RF power mode, sleep state, and call/DTMF actions."""

import sys
import serial

from scripts.lava_serial import BAUD, PORT, send_at


def show_status(ser: serial.Serial) -> None:
    """Print current modem, RF, signal, and SIM state."""
    for cmd in ("AT+CFUN?", "AT+CSQ", "AT+CIND?", "AT+ESIMS?", "AT+COPS?", "AT+ERAT?"):
        print(f"{cmd:10s} -> {send_at(ser, cmd).replace(chr(13) + chr(10), ' | ')}")


def set_rf_mode(mode: int, port: str = PORT, baud: int = BAUD) -> None:
    """Set AT+CFUN mode: 0 (min), 1 (full), or 4 (RF disabled)."""
    if mode not in (0, 1, 4):
        raise ValueError("CFUN mode must be 0, 1, or 4")
    with serial.Serial(port, baud, timeout=0.5) as ser:
        print(f"AT+CFUN={mode} -> {send_at(ser, f'AT+CFUN={mode}', timeout=2.0)}")


def set_sleep_mode(enabled: int, port: str = PORT, baud: int = BAUD) -> None:
    """Set AT+ESLP sleep mode (0 or 1)."""
    if enabled not in (0, 1):
        raise ValueError("ESLP mode must be 0 or 1")
    with serial.Serial(port, baud, timeout=0.5) as ser:
        print(f"AT+ESLP={enabled} -> {send_at(ser, f'AT+ESLP={enabled}')}")


def hangup_call(port: str = PORT, baud: int = BAUD) -> None:
    """Send AT+CHUP to hang up an active call."""
    with serial.Serial(port, baud, timeout=0.5) as ser:
        print(f"AT+CHUP -> {send_at(ser, 'AT+CHUP')}")


def send_dtmf(tone: str, port: str = PORT, baud: int = BAUD) -> None:
    """Send a DTMF tone via AT+VTS (valid during an active call)."""
    with serial.Serial(port, baud, timeout=0.5) as ser:
        print(f"AT+VTS={tone} -> {send_at(ser, f'AT+VTS={tone}')}")


def interactive_modem(port: str = PORT, baud: int = BAUD) -> None:
    """Interactive submenu for modem and power controls."""
    with serial.Serial(port, baud, timeout=0.5) as ser:
        send_at(ser, "AT+CMEE=2")
        show_status(ser)

    print("\nActions: [1] Full RF (CFUN=1)  [2] RF off (CFUN=4)  [3] Min power (CFUN=0)")
    print("         [4] Sleep ON (ESLP=1) [5] Sleep OFF (ESLP=0) [6] Hangup (CHUP)")
    choice = input("Select action (Enter to cancel): ").strip()
    actions = {
        "1": lambda: set_rf_mode(1, port, baud),
        "2": lambda: set_rf_mode(4, port, baud),
        "3": lambda: set_rf_mode(0, port, baud),
        "4": lambda: set_sleep_mode(1, port, baud),
        "5": lambda: set_sleep_mode(0, port, baud),
        "6": lambda: hangup_call(port, baud),
    }
    if choice in actions:
        actions[choice]()


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "cfun":
        set_rf_mode(int(sys.argv[2]))
    elif len(sys.argv) == 3 and sys.argv[1] == "sleep":
        set_sleep_mode(int(sys.argv[2]))
    elif len(sys.argv) == 2 and sys.argv[1] == "hangup":
        hangup_call()
    else:
        interactive_modem()
