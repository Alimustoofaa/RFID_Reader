import serial
import time
import os
import argparse
from typing import Set, List

# ===== CRC-16 (poly 0x8408) same as reader.js example =====
def crc16_8408(data: bytes) -> int:
    value = 0xFFFF
    for b in data:
        value ^= b
        for _ in range(8):
            if value & 0x0001:
                value = (value >> 1) ^ 0x8408
            else:
                value >>= 1
    return value & 0xFFFF


def read_exact(ser: serial.Serial, n: int, timeout_s: float = 1.0) -> bytes:
    deadline = time.time() + timeout_s
    buf = bytearray()
    while len(buf) < n and time.time() < deadline:
        chunk = ser.read(n - len(buf))
        if chunk:
            buf.extend(chunk)
    return bytes(buf)


def inventory_once(ser: serial.Serial) -> List[str]:
    # Inventory command
    inventory_cmd = bytes([0x04, 0xFF, 0x01, 0x1B, 0xB4])
    ser.write(inventory_cmd)

    first = read_exact(ser, 1, timeout_s=1.0)
    if len(first) != 1:
        return []

    length = first[0]
    if length == 0:
        return []

    rest = read_exact(ser, length, timeout_s=1.0)
    if len(rest) != length:
        return []

    frame = first + rest

    # Minimum structure:
    # [len][addr][cmd][status] ... [crc_lo][crc_hi]
    if len(frame) < 1 + 1 + 1 + 1 + 2:
        return []

    payload = frame[:-2]
    crc_lo = frame[-2]
    crc_hi = frame[-1]
    crc_rx = (crc_hi << 8) | crc_lo  # little-endian
    crc_calc = crc16_8408(payload)

    if crc_rx != crc_calc:
        return []

    data = frame[4:-2]
    if not data:
        return []

    tag_count = data[0]
    p = 1
    tags = []

    for _ in range(tag_count):
        if p >= len(data):
            break
        tag_len = data[p]
        p += 1
        if p + tag_len > len(data):
            break
        tag_bytes = data[p:p + tag_len]
        p += tag_len
        tags.append(tag_bytes.hex().upper())

    return tags


# ===== Utility for saving unique UIDs =====
def load_existing_uids(path: str) -> Set[str]:
    if not os.path.exists(path):
        return set()

    uids = set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s:
                uids.add(s.upper())
    return uids


def append_uid(path: str, uid: str) -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(uid + "\n")
        f.flush()


def main():
    parser = argparse.ArgumentParser(description="RFID UID Reader")
    parser.add_argument("--port", required=True, help="Serial port (e.g., COM7 or /dev/ttyUSB0)")
    parser.add_argument("--baud", type=int, default=57600, help="Baudrate (default: 57600)")
    parser.add_argument("--output", default="uids.txt", help="Output file for unique UIDs")
    parser.add_argument("--interval", type=float, default=0.15, help="Polling interval in seconds")

    args = parser.parse_args()

    unique_uids = load_existing_uids(args.output)
    print(f"Loaded {len(unique_uids)} existing UID(s) from {args.output}")

    with serial.Serial(args.port, baudrate=args.baud, timeout=0.1) as ser:
        ser.reset_input_buffer()
        ser.reset_output_buffer()

        print("Reading... (Press Ctrl+C to stop)")
        try:
            while True:
                tags = inventory_once(ser)
                for uid in tags:
                    if uid not in unique_uids:
                        unique_uids.add(uid)
                        append_uid(args.output, uid)
                        print(f"NEW UID: {uid} (total unique: {len(unique_uids)})")
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
