import serial
import threading

uart_lock = threading.Lock()

def gencrc(data: bytes | list[int]) -> int:
	crc = 0xFF
	for byte in data:
		crc ^= byte
		for _  in range(8):
			if (crc & 0x80) != 0:
				crc = ((crc << 1) ^ 0x31) & 0xFF
			else:
				crc = (crc << 1) & 0xFF
	return crc

def send(data):
	with uart_lock:
		ser = serial.Serial('/dev/serial/by-path/platform-3f980000.usb-usb-0:1.1.3:1.0-port0', 9600, timeout=2)

		crc8 = gencrc(data)

		data.append(crc8)

		ser.write(bytes(data))

		result = ser.read(len(data) - 1)
		ser.close()

		return result
