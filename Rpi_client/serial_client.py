import serial
import time

ser = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
time.sleep(2)  # Arduino reset delay

print("Use W A S D, X to stop, Q to quit")

while True:
    cmd = input(">").upper()

    if cmd == 'Q':
        break

    if cmd in ['W','A','S','D','X']:
        ser.write((cmd + '\n').encode())

ser.close()
