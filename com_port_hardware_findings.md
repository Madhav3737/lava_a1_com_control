# Lava A1 — COM Port Hardware & AT Control Findings

Date: 6 December 2026  
Serial port: `/dev/ttyUSB0` (`9600 8N1`, USB `0e8d:0003`)

## 1. USB Interface 1 (`1-2:1.1`) & `cdc_acm` Binding Failure

Inspecting `lsusb -v -d 0e8d:0003`, `/sys/bus/usb/devices/1-2:1.1/`, `lsmod`, `modinfo`, and `dmesg` established why Interface 1 shows `Driver=[none]`:

- `1-2:1.0` (`interface`: `COM(data_if)`, modalias `usb:v0E8Dp0003d0100dc02dsc00dp00ic0Aisc00ip00in00`) is claimed first by the `option` driver (`option 1-2:1.0: GSM modem (1-port) converter detected`), creating `/dev/ttyUSB0`.
- `1-2:1.1` (`interface`: `COM(comm_if)`, modalias `usb:v0E8Dp0003d0100dc02dsc00dp00ic02isc02ip01in01`) exposes Endpoint `0x84` IN Interrupt (`wMaxPacketSize 0x0010` = 16 bytes, `bInterval 3` / `3ms`) and a CDC Union descriptor declaring `bMasterInterface 1` and `bSlaveInterface 0`.
- Although `cdc_acm` is loaded and has matching aliases (`usb:v*p*d*dc*dsc*dp*ic02isc02ip01in*` and `usb:v0E8Dp0003d*dc*dsc*dp*ic*isc*ip*in*`), `dmesg` logs:
  ```text
  cdc_acm 1-2:1.1: probe with driver cdc_acm failed with error -16
  ```
- Error `-16` (`-EBUSY`) occurs because `cdc_acm` tries to claim the CDC Union slave data interface (`1-2:1.0`), which is already bound to `option`.
- USB Configurations 2 (Bus Powered, 98 mA) and 3 (Self Powered, 0 mA) expose the same two interfaces and endpoints as Configuration 1.

## 2. Chipset, Board & Firmware Identification

Enabling verbose error reporting (`AT+CMEE=2`, previously `1`) changed `+CME ERROR: 100` to `+CME ERROR: unknown`. Querying standard and MediaTek AT commands returned:

| Command | Response | Meaning |
| --- | --- | --- |
| `AT+ECHIP?` | `+ECHIP: MT6261D` | Exact silicon chipset |
| `AT+CGMM` | `+CGMM: MTK2` | Modem model |
| `AT+EMOD?` | `+EMOD: LAVA A1` | Phone model |
| `AT+CGMR` / `AT+GMR` | `+CGMR: LAVA_A1_24M_32M_V1.0_M026_20200426_ENG_IN, 2020/04/26 10:13` | Firmware build (24 Mbit / 3 MB flash, 32 Mbit / 4 MB RAM) |
| `AT+ECAL?` | `+ECAL: 1` | Calibration flag |
| `AT+EGMR=0,0` | `+EGMR: "MT6261"` | Chipset family |
| `AT+EGMR=0,1` | `+EGMR: "2000.00.00"` | Date field |
| `AT+EGMR=0,2` | `+EGMR: "1.0"` | Version field |
| `AT+EGMR=0,3` | `+EGMR: "LAVA_A1_24M_32M_V1.0_M026_20200426_ENG_IN"` | Software version |
| `AT+EGMR=0,4` | `+EGMR: "FISE61M_11C_HW"` | Hardware platform / MAUI 11C branch |
| `AT+EGMR=0,5` | `+EGMR: "LA16C20GB516538                                          PP 10P"` | Barcode / serial |
| `AT+EGMR=0,7` | `+EGMR: "358222661786291"` | IMEI 1 |
| `AT+EGMR=0,8` | `+AUDIO: "0"`, `+IMAGE: "0"`, `+FONT: "0"`, `+STR: "0"` | Resource flags |
| `AT+EGMR=0,9` | `+EGMR: "78"` | NV/board value |
| `AT+EGMR=0,10` | `+EGMR: "358222661786309"` | IMEI 2 |

(`AT+EGMR=?` -> `+EGMR: (0,1),(0-5,7-12)`; mode `0` is read and `1` is write.)

## 3. Hardware Control & Telemetry Over `/dev/ttyUSB0`

### 3.1 Keypad Emulation & Event Streaming (`AT+CKPD`, `AT+CMEC`, `AT+CMER`, `AT+EKPD`)
- `AT+CMEC?` -> `+CMEC: 2, 0, 0` (`AT+CMEC=?` -> `+CMEC: (0,2),(0),(0)`): both phone and host keypad control enabled.
- `AT+CMER?` -> `+CMER: 0,0,0,0,0` (`AT+CMER=?` -> `+CMER: (0-3), (0-2), (0), (0-2), (0,1)`).
- Setting `AT+CMER=1,2,0,2,0` enabled live keypad event reporting:
  - Sending `AT+CKPD="1"` returned `+CKEV: 49,1` followed by `+CKEV: 49,0` (key `'1'` press and release).
  - Sending `AT+CKPD="U"` and `AT+CKPD="C"` returned `OK` (`"C"` emitted no `+CKEV`).
- `AT+EKPD=?` -> `+EKPD: (0,1)`; `AT+EKPD=1` and `AT+EKPD=0` both returned `OK` and updated `AT+EKPD?`.

### 3.2 Live ADC Hardware Telemetry (`AT+EADC`)
- `AT+EADC=?` -> `+EADC: (0,1)`.
- `AT+EADC=1` streamed periodic `+EADC:` readings across five channels, e.g.:
  - `+EADC: 4.11,75.34,0.00,0.18,4.13`
  - `+EADC: 4.11,75.34,0.00,0.17,4.15`
  - `+EADC: 4.11,75.34,0.00,0.16,4.15`
- `AT+EADC=0` stopped the stream cleanly.

### 3.3 Factory LED & LCD Handlers (`AT+ELED`, `AT+ELCM`)
- `AT+ELED`, `AT+ELED?`, `AT+ELED=?`, `AT+ELED=0`, `AT+ELED=1`, and `AT+ELED=2` all returned `LED AT OK` followed by `OK` (physical LED/backlight effect should be verified visually on the handset).
- `AT+ELCM`, `AT+ELCM?`, `AT+ELCM=?`, and `AT+ELCM=<args>` variants printed `LCM AT OK` followed by `ERROR`.

### 3.4 Modem, Power, Sleep, Indicators & UART Routing
- `AT+CIND?` -> `+CIND: 5,3,0,0,0,0,0` (`AT+CIND=?`: `battchg (0-5)`, `signal (0-5)`, `service (0,1)`, `message (0,1)`, `call (0,1)`, `roam (0,1)`, `smsfull (0,1)`).
- `AT+CFUN?` -> `+CFUN: 1` (`AT+CFUN=?` -> `+CFUN: (0,1,4),(0,1)` for min, full, and RF-off modes).
- `AT+ESLP=?` -> `+ESLP: (0,1)` (sleep mode control).
- `AT+ESUO?` -> `+ESUO: 4, 4` (`AT+ESUO=?` -> `+ESUO: (4-5)` UART port routing; kept on `4` so the USB AT port remains active).
- `AT+VTS=?` -> `+VTS: 0,1,2,3,4,5,6,7,8,9,A,B,C,D,#,*` (DTMF tone generation).
- Other supported modem/call queries: `AT+CSQ`, `AT+CSQ=?`, `AT+ESIMS?` (`0`), `AT+COPS?` (`0`), `AT+ERAT?` (`0,0,0,0`), `AT+CHUP` (`OK`), `AT+CHLD=?`, `AT+CCWA?` (`0`), `AT+CCFC=?`, `AT+CLIP=?` (`AT+CLIP?` -> `+CME ERROR: SIM not inserted`), `AT+CNUM` (`OK`), `AT+CSCS?` (`"UCS2"`, `AT+CSCS=?` includes `UCS2_0X81`).

## 4. Commands Not Exposed in This COM Port Mode

The following returned `+CME ERROR: unknown` on `/dev/ttyUSB0` (consistent with a slim 24 Mbit / 32 Mbit MAUI 11C ATCI build):

- **Hardware/peripherals**: `AT+EGPIO`, `AT+EPWM`, `AT+EVIB` / `AT+EVIBR`, `AT+CLVL`, `AT+CRSL`, `AT+CMUT`, `AT+ESPK`, `AT+EAUD`, `AT+ECAM`, `AT+EFM`, `AT+EBT`, `AT+CBC`, `AT+CCLK`
- **Serial config**: `AT+IPR`, `AT+ICF`, `AT+IFC`
- **Personal data & storage**: `AT+CPBS`, `AT+CPBR`, `AT+CMGF`, `AT+CPMS`, `AT+EFS`, `AT+EFSR`
- **Command list**: `AT+CLAC`
