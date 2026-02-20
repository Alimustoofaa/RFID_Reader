# RFID UID Reader (Python)

A simple Python script to continuously read RFID tags via serial port,
validate frames using CRC-16 (poly 0x8408), and store unique UIDs into a
file.

------------------------------------------------------------------------

## Features

-   Serial communication (Windows & Linux)
-   CRC-16 (0x8408) validation
-   Continuous inventory polling
-   Unique UID filtering (no duplicates)
-   Command-line arguments support
-   Configurable baudrate and polling interval

------------------------------------------------------------------------

## Requirements

-   Python 3.8+
-   pyserial

Install dependency:

``` bash
pip install pyserial
```

------------------------------------------------------------------------

## Usage

### Basic

``` bash
python rfid_reader.py --port COM7
```

### Linux Example

``` bash
python rfid_reader.py --port /dev/ttyUSB0 --baud 57600 --output tags.txt
```

### Custom Polling Interval

``` bash
python rfid_reader.py --port COM3 --interval 0.05
```

------------------------------------------------------------------------

## Arguments

  Argument     Description
  ------------ -------------------------------------------------
  --port       Serial port (COM7 or /dev/ttyUSB0)
  --baud       Baudrate (default: 57600)
  --output     Output file for unique UIDs (default: uids.txt)
  --interval   Polling interval in seconds (default: 0.15)

------------------------------------------------------------------------

## Output

The script appends unique RFID UIDs to the output file:

Example:

    E20034120123456789012345
    E20034120123456789012346

------------------------------------------------------------------------

## Stop Program

Press:

    Ctrl + C

------------------------------------------------------------------------

## Notes

-   Make sure the correct serial port is selected.
-   If no data is received, check wiring and baudrate settings.
-   Works on Windows and Linux.
