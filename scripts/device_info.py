#!/usr/bin/env python3
"""Read hardware, chipset, firmware, and status details from Lava A1."""

import serial

from scripts.lava_serial import BAUD, PORT, send_at

INFO_QUERIES = [
    ("Chipset", "AT+ECHIP?"),
    ("Model (CGMM)", "AT+CGMM"),
    ("Model (EMOD)", "AT+EMOD?"),
    ("Firmware", "AT+CGMR"),
    ("Calibrated", "AT+ECAL?"),
    ("EGMR Chipset", "AT+EGMR=0,0"),
    ("EGMR Date", "AT+EGMR=0,1"),
    ("EGMR Version", "AT+EGMR=0,2"),
    ("EGMR SW", "AT+EGMR=0,3"),
    ("EGMR HW", "AT+EGMR=0,4"),
    ("EGMR Barcode", "AT+EGMR=0,5"),
    ("EGMR IMEI 1", "AT+EGMR=0,7"),
    ("EGMR Resources", "AT+EGMR=0,8"),
    ("EGMR Value 9", "AT+EGMR=0,9"),
    ("EGMR IMEI 2", "AT+EGMR=0,10"),
    ("Indicators", "AT+CIND?"),
    ("Signal (CSQ)", "AT+CSQ"),
    ("SIM Status", "AT+ESIMS?"),
    ("RF Mode (CFUN)", "AT+CFUN?"),
    ("Keypad Mode", "AT+CMEC?"),
    ("UART Port", "AT+ESUO?"),
]


def read_device_info(port: str = PORT, baud: int = BAUD) -> None:
    """Query and print verified read-only device and modem information."""
    with serial.Serial(port, baud, timeout=0.3) as ser:
        send_at(ser, "AT+CMEE=2")
        for label, cmd in INFO_QUERIES:
            resp = send_at(ser, cmd).replace("\r\n", " | ")
            print(f"{label:16s} ({cmd:12s}): {resp}")


if __name__ == "__main__":
    read_device_info()
