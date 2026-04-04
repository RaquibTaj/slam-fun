import asyncio
import websockets
import cv2
import json
import serial
import time

# from gpiozero import AngularServo  # Uncomment when ready for real motors

# CONFIG
SERVER_IP = "192.168.2.60"  # CHANGE THIS to your PC's IP
SERVER_PORT = 8765
SERIAL_PORT = '/dev/ttyACM0' # Check this: might be /dev/ttyUSB0
BAUD_RATE = 9600

# Setup Serial
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    ser.flush()
    print(f"Serial connected on {SERIAL_PORT}")
except Exception as e:
    print(f"Serial Error: {e}")
    ser = None

async def pi_client():
    uri = f"ws://{SERVER_IP}:{SERVER_PORT}"
    cap = cv2.VideoCapture(0)
    cap.set(3, 320)
    cap.set(4, 240)

    print(f"Connecting to {uri}...")
    async with websockets.connect(uri) as websocket:
        print("Connected!")
        
        while True:
            # 1. SEND VIDEO
            ret, frame = cap.read()
            if ret:
                _, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 50])
                await websocket.send(buffer.tobytes())

            # 2. RECEIVE COMMAND
            response = await websocket.recv()
            data = json.loads(response)
            motor_cmd = data.get("cmd", "X")

            # 3. WRITE TO ARDUINO
            if ser and ser.is_open:
                # Encode string to bytes (e.g., 'W' -> b'W')
                ser.write(motor_cmd.encode('utf-8'))
                # print(f"Sent to Arduino: {motor_cmd}") 

    cap.release()

if __name__ == "__main__":
    asyncio.run(pi_client())