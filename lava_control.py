#!/usr/bin/env python3
"""Interactive service launcher for controlling the Lava A1 over /dev/ttyUSB0."""

import sys
import serial

from scripts.adc_monitor import monitor_adc
from scripts.device_info import read_device_info
from scripts.factory_led_lcm import interactive_factory_test
from scripts.keypad_listener import listen_keypad
from scripts.keypad_remote import interactive_remote
from scripts.lava_serial import BAUD, KEYPAD_LAYOUT, PORT
from scripts.make_call import make_call
from scripts.modem_control import interactive_modem
from scripts.open_menu import open_menu
from scripts.type_number import DEFAULT_NUMBER, type_number


def run_type_number() -> None:
    """Prompt for an optional number (default 987654321) and type it on the phone."""
    raw = input(f"Enter number [{DEFAULT_NUMBER}]: ").strip()
    type_number(raw or DEFAULT_NUMBER)


def run_make_call() -> None:
    """Prompt for an optional number (default 987654321), enter it, and press Call ('S')."""
    raw = input(f"Enter number to call [{DEFAULT_NUMBER}]: ").strip()
    make_call(raw or DEFAULT_NUMBER)


def run_adc_monitor() -> None:
    """Prompt for optional duration and start ADC telemetry stream."""
    raw = input("Duration in seconds (Enter for continuous until Ctrl-C): ").strip()
    monitor_adc(duration=float(raw) if raw else None)


def run_keypad_listener() -> None:
    """Prompt for optional duration and start +CKEV/+CIEV listener."""
    raw = input("Duration in seconds (Enter for continuous until Ctrl-C): ").strip()
    listen_keypad(duration=float(raw) if raw else None)


def show_keypad_map() -> None:
    """Display the verified Lava A1 physical key to AT+CKPD mapping."""
    print("\nVerified Lava A1 AT+CKPD Key Map:")
    for name, code in KEYPAD_LAYOUT.items():
        print(f"  {name:14s} -> {code!r}")
    print("  digits/symbols -> '0'-'9', '*', '#'")


SERVICES = [
    ("1", "Open Main Menu", "Wake phone with random key, then press Left Softkey '['", open_menu),
    ("2", "Type Number", "Wake phone with random key, then dial digits (default 987654321)", run_type_number),
    ("3", "Keypad Remote", "Interactive remote keypad & macro sender", interactive_remote),
    ("4", "Keypad Event Listener", "Stream live +CKEV key presses & +CIEV indicators", run_keypad_listener),
    ("5", "ADC Telemetry Monitor", "Stream live 5-channel hardware ADC readings (AT+EADC=1)", run_adc_monitor),
    ("6", "Device & Hardware Info", "Read chipset, firmware, board, IMEIs, signal & status", read_device_info),
    ("7", "Modem / RF / Sleep Control", "Inspect status and toggle AT+CFUN, AT+ESLP, or AT+CHUP", interactive_modem),
    ("8", "Factory LED / LCD Hooks", "Trigger AT+ELED (0/1/2) and AT+ELCM factory handlers", interactive_factory_test),
    ("9", "Show Keypad Layout Map", "Print verified Lava A1 to AT+CKPD key codes", show_keypad_map),
    ("10", "Make a Call", "Wake phone, enter number, and press Call key 'S'", run_make_call),
]


def print_menu() -> None:
    """Print the numbered service menu."""
    print(f"\n=== Lava A1 COM Port Control ({PORT} @ {BAUD}) ===")
    for num, title, desc, _ in SERVICES:
        print(f"  [{num}] {title:25s} - {desc}")
    print("  [0] Exit")


def dispatch(choice: str) -> bool:
    """Execute the service matching `choice`. Returns False to exit."""
    if choice in {"0", "q", "quit", "exit"}:
        return False

    by_num = {num: (title, fn) for num, title, _, fn in SERVICES}
    if choice not in by_num:
        print(f"Invalid selection: {choice!r}")
        return True

    title, fn = by_num[choice]
    print(f"\n--- Running: {title} ---")
    try:
        fn()
    except (serial.SerialException, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}")
    except KeyboardInterrupt:
        print("\nInterrupted.")
    return True


def main() -> None:
    """Run CLI argument mode or interactive numbered menu loop."""
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg in {"-l", "--list"}:
            print_menu()
            return
        dispatch(arg)
        return

    while True:
        print_menu()
        try:
            choice = input("\nSelect service number: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not dispatch(choice):
            break


if __name__ == "__main__":
    main()
