# Lava A1 — What We Can Do Over the COM Port (`/dev/ttyUSB0`)

Date: 6 December 2026  
Interface: `/dev/ttyUSB0` (`9600` baud, `8N1`, Linux `option` driver on USB `0e8d:0003`)  
Target: Lava A1 (`MT6261D`, `FISE61M_11C_HW`, `LAVA_A1_24M_32M_V1.0_M026_20200426_ENG_IN`)

---

## Executive Summary

In booted **COM Port** mode, the Lava A1 exposes a slim MediaTek MAUI 11C AT Command Interpreter (`ATCI`) over `/dev/ttyUSB0`. While low-level peripheral drivers (GPIO, PWM, audio gains, vibrator, camera, FM, Bluetooth) and personal data/storage commands (phonebook, SMS, filesystem) are not compiled into this AT command table, the COM port still provides **significant hardware-interaction, UI-automation, telemetry, and modem-control capabilities** from Kali Linux.

---

## 1. Remote UI & Hardware Control via Keypad Emulation (`AT+CKPD`, `AT+CMEC`, `AT+EKPD`)

Because `AT+CMEC?` is `+CMEC: 2, 0, 0` (host + handset keypad control enabled), Kali Linux can drive the phone's user interface programmatically using `AT+CKPD`:

- **Verified working**:
  - `AT+CKPD=?` -> `OK`
  - `AT+CKPD="1"` -> `OK` (triggers key `'1'` in the phone's UI/MMI state machine)
  - `AT+CKPD="U"` -> `OK`
  - `AT+CKPD="C"` -> `OK`
  - `AT+EKPD=1` / `AT+EKPD=0` -> `OK` (toggles `AT+EKPD?` between `1` and `0`)
- **Why this is significant**:
  Even though direct peripheral AT commands (such as flashlight/torch, FM radio, Bluetooth, audio player, or settings toggles) return `+CME ERROR: unknown`, **any feature reachable through the phone's keypad menu can be scripted from Linux** via sequences of `AT+CKPD` keystrokes (for example, automating menu navigation, dialing/clearing entries, or toggling built-in phone tools through the UI).

---

## 2. Live Keypad & Status Event Streaming (`AT+CMER`, `AT+CIND`)

The phone supports unsolicited event reporting (`AT+CMER=?` -> `+CMER: (0-3), (0-2), (0), (0-2), (0,1)`):

- **Real-time keypress capture (`+CKEV`)**:
  - Enabling `AT+CMER=1,2,0,2,0` turns on keypad and indicator event notifications.
  - Key events arrive asynchronously as `+CKEV: <keycode>,<state>` (`1` = press, `0` = release). Verified with `AT+CKPD="1"`, which emitted `+CKEV: 49,1` followed by `+CKEV: 49,0` (`49` = ASCII `'1'`).
  - **Use case**: Use the Lava A1 keypad as a physical input controller / macro pad for Kali Linux scripts, or verify automated UI sequences in real time.
- **System indicator polling (`AT+CIND?`)**:
  - Returns `+CIND: 5,3,0,0,0,0,0` covering 7 indicators:
    1. `battchg` (`0–5`)
    2. `signal` (`0–5`)
    3. `service` (`0,1`)
    4. `message` (`0,1`)
    5. `call` (`0,1`)
    6. `roam` (`0,1`)
    7. `smsfull` (`0,1`)

---

## 3. Continuous Hardware ADC & Battery Telemetry (`AT+EADC`)

Even though standard `AT+CBC` returns `+CME ERROR: unknown`, MediaTek's proprietary ADC monitor `AT+EADC` is enabled (`AT+EADC=?` -> `+EADC: (0,1)`):

- Sending `AT+EADC=1` starts a live telemetry stream over `/dev/ttyUSB0` with 5 floating-point channels, e.g.:
  ```text
  +EADC: 4.11,75.34,0.00,0.18,4.13
  +EADC: 4.11,75.34,0.00,0.17,4.15
  +EADC: 4.11,75.34,0.00,0.16,4.15
  ```
- Sending `AT+EADC=0` stops the stream.
- **Why this is significant**: Provides direct access to live analog/PMIC measurements (including ~4.11–4.15 V battery/supply voltage) for battery discharge profiling, charger monitoring, or hardware diagnostics from Linux without opening the phone.

---

## 4. Modem, RF, Power-Mode & Call/DTMF Control

With a SIM card inserted (currently `AT+ESIMS?` returns `+ESIMS: 0`), the COM port exposes core GSM modem controls:

- **RF & functionality level (`AT+CFUN`)**:
  - `AT+CFUN=?` -> `+CFUN: (0,1,4),(0,1)` (currently `+CFUN: 1`).
  - Supports switching between `1` (full functionality), `4` (RF disabled / flight-like mode), and `0` (minimum functionality).
- **Sleep mode control (`AT+ESLP`)**:
  - `AT+ESLP=?` -> `+ESLP: (0,1)` (enable/disable sleep behavior).
- **RF signal quality & network/SIM queries**:
  - `AT+CSQ` -> live RSSI / BER (e.g., `+CSQ: 15, 99` to `18, 99`).
  - `AT+ESIMS?` (SIM presence), `AT+COPS?` (operator state), `AT+ERAT?` (radio access technology), `AT+CLIP=?` (caller ID support).
- **Call control & DTMF tone generation**:
  - `AT+CHUP` (`OK`, hang up active call), `AT+CHLD=?` (`(0, 1, 1x, 2, 2x, 3, 4, 5)`), `AT+CCWA?`, `AT+CCFC=?`, `AT+CNUM`.
  - `AT+VTS=?` -> `+VTS: 0,1,2,3,4,5,6,7,8,9,A,B,C,D,#,*` (DTMF tone transmission during calls).

---

## 5. Hardware & Factory Diagnostics (`AT+EGMR`, `AT+ECHIP`, `AT+ELED`, `AT+ELCM`)

- **Chipset, board, and NVRAM identity reads (`AT+EGMR=0,<index>`)**:
  - Read silicon ID (`AT+ECHIP?` -> `MT6261D`, `AT+EGMR=0,0` -> `MT6261`), hardware branch (`FISE61M_11C_HW`), firmware string (`LAVA_A1_24M_32M_V1.0_M026_20200426_ENG_IN`), calibration state (`AT+ECAL?` -> `1`), production barcode (`AT+EGMR=0,5`), and both IMEIs (`0,7` and `0,10`).
  - *Caution*: `AT+EGMR=?` reports `(0,1),(0-5,7-12)`, where `1` is write mode. Keep to `0` (read mode) to avoid overwriting calibration or IMEI NV items.
- **Factory LED / LCD AT hooks (`AT+ELED`, `AT+ELCM`)**:
  - `AT+ELED`, `AT+ELED=0`, `AT+ELED=1`, and `AT+ELED=2` return `LED AT OK` + `OK` (physical effect on torch/keypad LEDs should be observed visually on the device).
  - `AT+ELCM` recognizes the command (`LCM AT OK`) but returned `ERROR` for all tested arguments.
- **UART routing (`AT+ESUO`)**:
  - `AT+ESUO?` -> `+ESUO: 4, 4` (`(4-5)`). Leave on `4` during normal COM usage; switching to `5` may route ATCI off the USB port until reboot.

---

## 6. Practical Ways to Use This Today from Kali Linux

### A. Read-only hardware & ADC telemetry logger (`python3` + `pyserial`)
```python
import serial, time

with serial.Serial("/dev/ttyUSB0", 9600, timeout=0.5) as ser:
    ser.write(b"AT+CMEE=2\r")
    time.sleep(0.2)
    ser.reset_input_buffer()
    ser.write(b"AT+EADC=1\r")
    end = time.time() + 10
    while time.time() < end:
        line = ser.readline().decode(errors="replace").strip()
        if line:
            print(line)
    ser.write(b"AT+EADC=0\r")
```

### B. Physical keypad listener (`+CKEV` event monitor)
```python
import serial

with serial.Serial("/dev/ttyUSB0", 9600, timeout=0.5) as ser:
    ser.write(b"AT+CMER=1,2,0,2,0\r")
    try:
        while True:
            line = ser.readline().decode(errors="replace").strip()
            if line:
                print(line)
    except KeyboardInterrupt:
        ser.write(b"AT+CMER=0,0,0,0,0\r")
```

### C. Scripted keypad press (`AT+CKPD`)
```python
import serial, time

with serial.Serial("/dev/ttyUSB0", 9600, timeout=0.5) as ser:
    ser.write(b'AT+CKPD="1"\r')
    time.sleep(0.3)
    print(ser.read(256).decode(errors="replace"))
```

---

## 7. Known Boundaries in Booted COM Port Mode

The following cannot be done directly over `/dev/ttyUSB0` in this booted AT mode (all returned `+CME ERROR: unknown`):

- Direct GPIO, PWM, vibrator, speaker/mic gain, camera, FM radio, or Bluetooth control via AT commands.
- Reading/writing contacts (`AT+CPBS`/`AT+CPBR`), SMS (`AT+CMGF`/`AT+CPMS`), or internal flash files (`AT+EFS`/`AT+EFSR`).
- Listing all commands via `AT+CLAC` or configuring baud/flow via `AT+IPR`/`AT+IFC`/`AT+ICF`.

Low-level flash/RAM access on `MT6261D` requires powered-off MediaTek BootROM (`BROM`) mode rather than booted OS `COM Port` AT mode.

