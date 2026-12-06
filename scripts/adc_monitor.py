#!/usr/bin/env python3
"""Stream live 5-channel hardware ADC readings from Lava A1 (AT+EADC=1)."""

import sys

from scripts.lava_serial import BAUD, PORT, stream_events


def monitor_adc(duration: float | None = None, port: str = PORT, baud: int = BAUD) -> None:
    """Start AT+EADC=1 telemetry and print readings until duration or Ctrl-C."""
    print("Streaming hardware ADC readings (press Ctrl-C to stop)...")
    stream_events("AT+EADC=1", "AT+EADC=0", duration=duration, port=port, baud=baud)


if __name__ == "__main__":
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else None
    monitor_adc(duration=seconds)
