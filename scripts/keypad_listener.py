#!/usr/bin/env python3
"""Listen for live Lava A1 keypad (+CKEV) and indicator (+CIEV) events."""

import sys

from scripts.lava_serial import BAUD, PORT, stream_events


def listen_keypad(duration: float | None = None, port: str = PORT, baud: int = BAUD) -> None:
    """Enable AT+CMER=1,2,0,2,0 and print incoming events until duration or Ctrl-C."""
    print("Listening for +CKEV / +CIEV events (press Ctrl-C to stop)...")
    stream_events("AT+CMER=1,2,0,2,0", "AT+CMER=0,0,0,0,0", duration=duration, port=port, baud=baud)


if __name__ == "__main__":
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else None
    listen_keypad(duration=seconds)
