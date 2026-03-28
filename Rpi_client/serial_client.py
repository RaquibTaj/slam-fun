import serial
import time

SERIAL_PORT = '/dev/ttyACM0'
BAUD_RATE = 9600
TIMEOUT = 1
ARDUINO_RESET_DELAY = 2
VALID_COMMANDS = {'W', 'A', 'S', 'D', 'X'}
EXIT_COMMAND = 'Q'

def initialize_serial_connection(port=SERIAL_PORT, baud_rate=BAUD_RATE, timeout=TIMEOUT):
    """Initialize serial connection to Arduino."""
    try:
        ser = serial.Serial(port, baud_rate, timeout=timeout)
        time.sleep(ARDUINO_RESET_DELAY)
        return ser
    except serial.SerialException as e:
        print(f"ERROR: Failed to connect to Arduino - {e}")
        raise

def print_controls():
    """Display available commands to the user."""
    print("Use W A S D, X to stop, Q to quit")

def process_command(cmd, ser):
    """Send command to Arduino if valid."""
    cmd_upper = cmd.upper()
    
    if cmd_upper == EXIT_COMMAND:
        return False
    
    if cmd_upper in VALID_COMMANDS:
        try:
            ser.write((cmd_upper + '\n').encode())
        except serial.SerialException as e:
            print(f"ERROR: Failed to send command - {e}")
    else:
        print(f"Invalid command: {cmd}. Use {', '.join(VALID_COMMANDS)} or {EXIT_COMMAND} to quit")
    
    return True

def run_serial_client():
    """Main serial client loop."""
    ser = initialize_serial_connection()
    print_controls()
    
    try:
        while True:
            cmd = input("> ")
            if not process_command(cmd, ser):
                break
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        ser.close()
        print("Serial connection closed")

if __name__ == "__main__":
    run_serial_client()
