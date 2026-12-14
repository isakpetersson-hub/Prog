import json
import serial
import time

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


def recieve(sensor, ser):
	ser.write(bytes([sensor]))

	data_type = ser.read(1)
	length = 0;
	match int.from_bytes(data_type):
		case 1:
			length = 16
		case 3:
			length = 4
	data = ser.read(length)
	crc = int.from_bytes(ser.read(1))
	recieved_data = bytearray(data)
	recieved_data.insert(0, int.from_bytes(data_type))
	crc8 = gencrc(recieved_data)
	if (crc8 == crc):
		return recieved_data
	else:
		return [crc8, crc]
