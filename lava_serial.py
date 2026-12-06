"""Shared pyserial helpers and verified Lava A1 keypad layout for AT+CKPD."""

import random
import time
import serial

PORT = "/dev/ttyUSB0"
BAUD = 9600

# Lava A1 physical keypad layout mapped to verified AT+CKPD codes (+CKEV tested):
#   Upper deck:
#     Left Softkey (Main Menu / Options) : "["   (+CKEV: 91)
#     Right Softkey (Contacts / Back)    : "]"   (+CKEV: 93)
#     Center / OK / Menu                 : "M"   (+CKEV: 77)
#     D-pad Up / Down / Left / Right     : "^", "V", "<", ">" (+CKEV: 94, 86, 60, 62)
#     Aux Up / Down                      : "U", "D" (+CKEV: 85, 68)
#     Green Call / Send                  : "S"   (+CKEV: 83)
#     Red End / Power (short: Home)      : "E"   (+CKEV: 69)
#   Alphanumeric 3x4 grid:
#     "0"-"9", "*", "#"                  : literal characters (+CKEV: 48-57, 42, 35)
KEYPAD_LAYOUT = {
    "left_softkey": "[",
    "right_softkey": "]",
    "ok": "M",
    "up": "^",
    "down": "V",
    "left": "<",
    "right": ">",
    "vol_up": "U",
    "vol_down": "D",
    "call": "S",
    "end": "E",
}

WAKE_KEYS = ("^", "V", "<", ">", "U", "D")


def send_at(ser: serial.Serial, cmd: str, timeout: float = 1.0) -> str:
    """Send an AT command and wait for OK or ERROR."""
    ser.reset_input_buffer()
    ser.write((cmd + "\r").encode("ascii"))
    deadline = time.monotonic() + timeout
    buf = b""
    while time.monotonic() < deadline:
        chunk = ser.read(256)
        if chunk:
            buf += chunk
            if b"OK\r\n" in buf or b"ERROR" in buf:
                break
        elif buf:
            break
    return buf.decode(errors="replace").strip()


def press_key(ser: serial.Serial, key: str, delay: float = 0.2) -> str:
    """Emulate a single keypress via AT+CKPD and verify OK."""
    resp = send_at(ser, f'AT+CKPD="{key}"')
    if "OK" not in resp:
        raise RuntimeError(f"AT+CKPD failed for {key!r}: {resp!r}")
    if delay > 0:
        time.sleep(delay)
    return resp


def wake_phone(ser: serial.Serial, settle: float = 0.4) -> str:
    """Press a random navigation key to turn the screen on, then return to idle."""
    status = send_at(ser, "AT")
    if "OK" not in status:
        raise RuntimeError(f"Modem did not respond to AT: {status!r}")

    wake_key = random.choice(WAKE_KEYS)
    resp = press_key(ser, wake_key, delay=settle)
    print(f"wake ({wake_key}) -> {resp}")
    # Short End-key press ensures idle home screen if the phone was already awake.
    end_resp = press_key(ser, KEYPAD_LAYOUT["end"], delay=0.25)
    print(f"idle ({KEYPAD_LAYOUT['end']}) -> {end_resp}")
    return wake_key


def stream_events(
    start_cmd: str,
    stop_cmd: str,
    duration: float | None = None,
    port: str = PORT,
    baud: int = BAUD,
) -> None:
    """Start an AT event/telemetry stream and stop cleanly on timeout or Ctrl-C."""
    with serial.Serial(port, baud, timeout=0.5) as ser:
        resp = send_at(ser, start_cmd)
        print(f"{start_cmd} -> {resp}")
        if "OK" not in resp:
            raise RuntimeError(f"Failed to start stream ({start_cmd}): {resp!r}")

        end_time = time.monotonic() + duration if duration is not None else None
        try:
            while end_time is None or time.monotonic() < end_time:
                line = ser.readline().decode(errors="replace").strip()
                if line:
                    print(line, flush=True)
        except KeyboardInterrupt:
            pass
        finally:
            stop_resp = send_at(ser, stop_cmd)
            print(f"{stop_cmd} -> {stop_resp}")
