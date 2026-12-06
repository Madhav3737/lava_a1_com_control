Lava A1 — USB Hardware & Communication Investigation Report
Investigation in progress
Kali Linux

Report date: 6 December 2026
1. Objective
We are investigating a Lava A1 keypad phone using Kali Linux over USB to understand its hardware interfaces, internal storage, firmware, communication protocols and the possibilities for interacting with it from Linux.

We agreed to investigate five areas, one by one:
1. Internal storage and files.
2. Hardware and firmware.
3. Contacts, SMS and call logs.
4. Available AT commands and modem functionality.
5. Communication and control from Kali Linux.
Our current investigation has concentrated on USB architecture and communication.
2. Device and test environment
Property	Observed value
Phone	Lava A1
USB manufacturer	MediaTek Inc.
USB Vendor ID	0e8d
USB Product ID (COM mode)	0003
USB Product ID (Mass Storage mode)	0002
USB version	2.0
USB connection speed	12 Mbps (Full Speed)
Linux distribution	Kali Linux
Kernel	6.16.8+kali-amd64
Serial device	/dev/ttyUSB0
Serial baud rate	9600
Serial format	8 data bits, no parity, 1 stop bit
USB serial driver	option

Additional test conditions:
- No SIM card inserted.
- No memory card inserted.
- Phone is unlocked.
- USB menu provides Mass Storage and COM Port modes.

3. USB operating modes
We investigated both USB modes.
3.1 Mass Storage mode
When the phone was switched to Mass Storage mode, Linux detected:
ID 0e8d:0002 MediaTek Inc. phone (mass storage mode)


The USB descriptor identified the product as:
iManufacturer: MediaTek Inc
iProduct: LAVA A1


Linux detected a block device:
sda  0B  disk  A1  usb


We then inspected the device using sg_inq and sg_readcap.

Results:
Test	Result
USB detection	Successful
Block device creation	Successful
SCSI inquiry	Vendor: LAVA, Product: A1
Capacity detection	Failed
Device readiness	Device not ready
Kernel message	Media removed, stopped polling

Interpretation: The phone exposes a USB Mass Storage interface, but Linux did not find an accessible storage medium.

Because there was no memory card inserted, one plausible explanation is that this mode exposes the removable memory-card slot. However, we have not established this conclusively.

We have not accessed the phone's internal flash storage.
3.2 COM Port mode
When switched to COM Port mode, Linux detected:
ID 0e8d:0003 MediaTek Inc. MT6227 phone


The actual USB product descriptor says LAVA A1.

Linux loaded the option USB serial driver and created:
/dev/ttyUSB0


This is our primary communication interface with the phone.

4. USB architecture investigation
This is the most detailed part of our investigation so far.

The phone advertises three USB configurations. The currently active configuration is configuration 1.

It contains two interfaces.
Lava A1 USB architecture
Lava A1

MediaTek USB device · 0e8d:0003

USB Configuration 1

Interface 0
Driver attached
CDC Data

option

Endpoints
- 0x01 OUT
- 0x81 IN

Serial device

/dev/ttyUSB0


Interface 1
No driver
CDC Communications

none

Advertised function
- Modem control
- AT-command protocol
- V.25ter

Linux binding

Not yet investigated further.




4.1 Interface 0 — CDC Data
From udevadm --attribute-walk, we found:
KERNELS=="1-2:1.0"
DRIVERS=="option"

ATTRS{bInterfaceClass}=="0a"
ATTRS{bInterfaceNumber}=="00"
ATTRS{bInterfaceProtocol}=="00"
ATTRS{bInterfaceSubClass}=="00"
ATTRS{bNumEndpoints}=="02"
ATTRS{interface}=="COM(data_if)"


This confirms that Linux has attached the option driver to the CDC Data interface.
4.2 Interface 1 — Communications
Earlier USB descriptor inspection showed:
- Interface class: Communications (0x02)
- Subclass: Abstract Control Model (0x02)
- Protocol: AT commands / V.25ter (0x01)
- CDC Header descriptor: 1.10
- CDC ACM capabilities: 0x0f
- CDC Union descriptor: master interface 1, slave interface 0
- CDC Call Management capabilities: 0x03
These descriptors indicate that the phone advertises a CDC ACM modem-style interface.

However, lsusb -t showed:
If 1, Class=Communications, Driver=[none]


Linux has not attached a driver to this interface.

This does not prevent AT communication through /dev/ttyUSB0, which we have already verified.

5. USB endpoint investigation
We inspected the sysfs directories for both endpoints:
/sys/bus/usb/devices/1-2:1.0/ep_01/
/sys/bus/usb/devices/1-2:1.0/ep_81/


5.1 Endpoint comparison
Property	Endpoint 0x01	Endpoint 0x81
Direction	OUT	IN
Meaning	Kali → Phone	Phone → Kali
Transfer type	Bulk	Bulk
Attributes	02	02
Maximum packet size	64 bytes	64 bytes
Interval	0 ms	0 ms

Both endpoints use USB Bulk transfers.

What is a Bulk transfer?

Bulk transfer is a USB communication method designed for reliable data delivery. It is commonly used for storage devices, printers and USB serial communication.
5.2 How data travels
When we type AT in Minicom, the communication path is conceptually:
Minicom

User enters AT command


/dev/ttyUSB0

Linux serial device


option driver

USB serial driver


Endpoint 0x01

OUT


Endpoint 0x81

IN




Lava A1 firmware

Processes command and returns response


This is the conceptual data path; the driver manages the underlying USB transfers.

6. Linux driver investigation
We examined the Linux option driver using modinfo.
6.1 Driver identification
filename: /lib/modules/6.16.8+kali-amd64/kernel/drivers/usb/serial/option.ko.xz

license: GPL v2
description: USB Driver for GSM modems
depends: usbcore,usbserial,usb_wwan
name: option


The driver is part of the Linux kernel's USB serial subsystem and supports numerous USB modem devices.
6.2 Compatibility alias
We searched the driver's aliases:
modinfo -F alias option | grep -i 'v0e8dp0003'


Result:
usb:v0E8Dp0003d*dc*dsc*dp*ic0Aisc00ip00in*


Decoded:
Pattern	Meaning
v0E8D	MediaTek Vendor ID
p0003	Product ID
d*	Any device revision
ic0A	CDC Data interface
isc00	Interface subclass 0
ip00	Interface protocol 0
in*	Any interface number

This explains why the option driver recognizes the phone's CDC Data interface.
6.3 Live driver binding
We ran:
readlink -f /sys/bus/usb/devices/1-2:1.0/driver


Result:
/sys/bus/usb/drivers/option


This confirms the actual live driver binding, rather than merely showing that a compatible alias exists.

7. AT command investigation
We used Minicom to communicate with the phone.

Command used to open the serial connection:
sudo minicom -D /dev/ttyUSB0 -b 9600


We also enabled Minicom's local echo so typed characters would be visible.
7.1 Tested commands
AT command	Result
AT	OK
ATI	'+CME ERROR: 100
AT+CGMI	'+CME ERROR: 100
AT+GMM	'+CME ERROR: 100
AT+CLAC	'+CME ERROR: 100
AT+CPIN?	'+CME ERROR: 100
AT+CSQ	'+CSQ: 18, 99 followed by OK

7.2 Interpretation
Basic communication works.

The AT command is a basic modem communication test. Receiving OK proves that the serial connection can send a command to the phone and receive a response.

AT+CSQ successfully returned signal-quality information.

The result was:
+CSQ: 18,99


Under the standard GSM signal-quality mapping, RSSI value 18 corresponds approximately to −77 dBm. The second value, 99, means the bit-error-rate information is unknown or unavailable.

Since no SIM is inserted, this result does not establish that the phone is registered on a mobile network.

Other commands returned +CME ERROR: 100.

We don't yet know the precise firmware-specific meaning of this error. It may indicate unsupported commands or other command-processing failures.

We should not assume the phone implements the full standard AT command set.

8. Commands and tools used so far
For reproducibility, here is our investigation log.
Tool / command	Purpose
lsusb	Identify connected USB devices
lsusb -v	Inspect USB descriptors
lsusb -t	Inspect USB hierarchy and driver bindings
lsblk	Identify block devices
sg_inq	Query SCSI device identity
sg_readcap	Query storage capacity
dmesg	Inspect kernel USB messages
stty	Inspect serial port settings
udevadm info	Inspect device properties and parent hierarchy
modinfo	Inspect kernel driver information
grep	Search driver aliases
readlink	Resolve live driver binding
ls -l	Inspect sysfs interface structure
cat	Read endpoint metadata
Minicom	Interact with the phone using AT commands

All the investigation commands so far have been read-only, except for sending harmless diagnostic AT commands. We have not intentionally modified phone data or firmware.

9. Current findings versus unknowns
It is important to distinguish what we have actually established from what remains a hypothesis.
Investigation area	Status	Findings
USB identification	Confirmed	MediaTek, LAVA A1
USB architecture	Confirmed	Two interfaces in active configuration
Linux USB driver	Confirmed	option bound to Interface 0
USB endpoints	Confirmed	Bulk IN/OUT, 64 bytes
Serial communication	Confirmed	/dev/ttyUSB0, AT responds
Mass Storage	Partial	Block device appears, no accessible medium
Internal flash	Unknown	Not accessed
Actual chipset	Unknown	MediaTek USB identity doesn't establish silicon model
Firmware version	Unknown	Not identified
Contacts and SMS	Unknown	Not investigated
Call logs	Unknown	Not investigated
Full AT command set	Partial	Only basic AT and CSQ confirmed
Interface 1 driver	Pending	Advertised CDC Communications interface, no driver


10. Next investigation steps
We should continue in a structured sequence rather than jumping between unrelated commands.
1. Finish USB interface investigation
   
   Inspect Interface 1 (1-2:1.1), its endpoints and descriptors. Understand why Linux has not attached a driver.
2. Investigate hardware identification
   
   Look for reliable ways to identify the actual chipset and hardware platform. USB product IDs alone are insufficient.
3. Investigate internal storage
   
   Determine whether the phone exposes internal flash, removable storage, or a vendor-specific access mechanism.
4. Investigate AT commands
   
   Explore supported read-only commands, modem information and available functionality.
5. Investigate personal data access
   
   Determine whether contacts, SMS and call logs are accessible through any documented interface.
6. Explore Kali interaction
   
   Understand what can be queried, controlled or automated through the USB connection.
Overall conclusion
We have established that the Lava A1 exposes a USB CDC-style modem/data interface in COM Port mode. Kali Linux recognizes its data interface using the option driver, creates /dev/ttyUSB0, and successfully communicates with the phone using basic AT commands.

The most valuable discovery so far is that we have mapped the connection from the physical USB device through its interfaces, kernel driver and endpoints all the way to a working serial communication channel.

We have investigated how Kali communicates with the phone, but we have not yet discovered how to access its internal storage, firmware or personal data. That is where the next phase begins.
