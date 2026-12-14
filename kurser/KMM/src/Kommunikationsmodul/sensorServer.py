import UART_recieve
import time
import serial

SEND_INTERVAL = 0.01 #sekunder mellan varje meddelande

def sensor_loop(rbt, stop):
	ser = serial.Serial('/dev/serial/by-path/platform-3f980000.usb-usb-0:1.1.2:1.0-port0', 9600, timeout=1)
	while not stop.is_set():
		try:
			#start = time.perf_counter()
			rbt.update_sensor(read_line_sensor(ser), read_distance_sensor(ser))
		finally:
			stop.wait(SEND_INTERVAL)
			#print(f"Tog {time.perf_counter() - start:.6f} s")

def read_line_sensor(ser):
	#start = time.perf_counter()
	result = UART_recieve.recieve(1, ser)
	#print(f"read_line_sensor Tog {time.perf_counter() - start:.6f} s")
	while (len(result) < 16):
		print(f"Got line length {len(result)} on vector")
		result = UART_recieve.recieve(1, ser)


	viktat1 = (result[1] << 24) | (result[2] << 16) | (result[3] << 8) | result[4]
	total1 = (result[5] << 8) | result[6]
	bitmap_fram = (result[7] << 8) | result[8]

	viktat2 = (result[9] << 24) | (result[10] << 16) | (result[11] << 8) | result[12]
	total2 = (result[13] << 8) | result[14]
	bitmap_bak = (result[15] << 8) | result[16]

	if (total1 != 0 | total2 != 0):
		value1 = viktat1/total1
		value2 = viktat2/total2
		#print(f"value1: {value1}, value2: {value2}")
		return [value1, value2, bitmap_fram, bitmap_bak] # Felet från mitten ska beräknas hos PD-regleringen
	return [7, 7, bitmap_fram, bitmap_bak]

def read_distance_sensor(ser):
	#start = time.perf_counter()
	result =  UART_recieve.recieve(2, ser)
	#print(f"result: {result}")
	#print(f"read_distance_sensor Tog {time.perf_counter() - start:.6f} s")
	while (len(result) < 4):
        	print(f"Got distance length {len(result)} on vector")
        	result = UART_recieve.recieve(2, ser)

	echo  = (result[1] << 24) | (result[2] << 16) | (result[3] << 8) | result[4]
	#print(f"echo{echo}")
	#print(f"read_distance_sensor Tog {time.perf_counter() - start:.6f} s")
	return ((echo/(2*(10**6)))*34300)/2
