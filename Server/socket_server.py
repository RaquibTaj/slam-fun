import socket
import struct
import cv2
import ollama
import sys
import threading
import time
from inputs import get_gamepad

# Configuration
HOST = '0.0.0.0'
PORT = 65432
SCREENSHOT_BUTTON = "BTN_TR"  # Xbox right bumper (shoulder button)
DEBOUNCE_DELAY = 0.1
BUFFER_SIZE = 4096
OLLAMA_MODEL = 'gemma3:4b'
SCREENSHOT_PATH = f"images/current_frame{time.time()}.jpg"
WINDOW_NAME = 'Pi Stream'
PROMPT = "What do you see in this image?, Describe briefly. Not more than 2 sentences."

# Global state
screenshot_trigger = False
gamepad_thread_running = True


def gamepad_listener(button_code=SCREENSHOT_BUTTON):
    """Listen for gamepad events and trigger screenshot on button press."""
    global screenshot_trigger, gamepad_thread_running
    
    try:
        while gamepad_thread_running:
            try:
                events = get_gamepad()
                for event in events:
                    if event.ev_type == 'Key' and event.state == 1:
                        if event.code == button_code:
                            screenshot_trigger = True
                            print("Screenshot triggered!")
                            time.sleep(DEBOUNCE_DELAY)
            except Exception as e:
                print(f"WARNING: Gamepad listener error - {e}")
                time.sleep(0.1)
    except Exception as e:
        print(f"ERROR: Gamepad listener crashed - {e}")


def setup_server_socket(host=HOST, port=PORT):
    """Create and bind server socket."""
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((host, port))
        server_socket.listen(5)
        print(f"INFO: Server bound to {host}:{port}")
        return server_socket
    except socket.error as e:
        print(f"ERROR: Failed to setup server socket - {e}")
        raise


def wait_for_client(server_socket):
    """Accept incoming client connection."""
    try:
        conn, addr = server_socket.accept()
        print(f"INFO: Client connected from {addr}")
        return conn
    except socket.error as e:
        print(f"ERROR: Failed to accept connection - {e}")
        raise


def receive_frame_size(conn, payload_size=struct.calcsize("Q")):
    """Receive and unpack frame size from client."""
    data = b""
    while len(data) < payload_size:
        packet = conn.recv(BUFFER_SIZE)
        if not packet:
            raise Exception("Connection lost while receiving frame size")
        data += packet
    
    msg_size = struct.unpack("Q", data[:payload_size])[0]
    return msg_size, data[payload_size:]


def receive_frame_data(conn, msg_size, remaining_data):
    """Receive frame data from client."""
    data = remaining_data
    while len(data) < msg_size:
        packet = conn.recv(BUFFER_SIZE)
        if not packet:
            raise Exception("Connection lost while receiving frame data")
        data += packet
    
    frame_data = data[:msg_size]
    remaining_data = data[msg_size:]
    
    if not frame_data:
        raise Exception("No frame data received")
    
    return frame_data, remaining_data


def decode_frame(frame_data):
    """Decode frame from bytes to OpenCV image."""
    frame = cv2.imdecode(frame_data, cv2.IMREAD_COLOR)
    if frame is None:
        raise Exception("Failed to decode frame")
    return frame


def save_and_analyze_frame(frame, output_path=SCREENSHOT_PATH):
    """Save frame and run Ollama analysis."""
    try:
        cv2.imwrite(output_path, frame)
        print(f"Frame saved to {output_path}")
        
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{
                'role': 'user',
                'content': PROMPT,
                'images': [output_path]
            }]
        )
        print("AI:", response['message']['content'])
    except Exception as e:
        print(f"ERROR: Analysis failed - {e}")


def display_frame(frame, window_name=WINDOW_NAME):
    """Display frame and handle window events."""
    cv2.imshow(window_name, frame)
    key = cv2.waitKey(1)
    if key == 13:  # Enter key
        raise Exception("User pressed Enter to stop")


def process_frame(frame):
    """Process frame: check for screenshot trigger and display."""
    global screenshot_trigger
    
    if screenshot_trigger:
        save_and_analyze_frame(frame)
        screenshot_trigger = False
    
    display_frame(frame)


def server_loop(conn, payload_size=struct.calcsize("Q")):
    """Main server loop to receive and process frames."""
    remaining_data = b""
    
    while True:
        try:
            msg_size, remaining_data = receive_frame_size(conn, payload_size)
            frame_data, remaining_data = receive_frame_data(conn, msg_size, remaining_data)
            frame = decode_frame(frame_data)
            process_frame(frame)
        except Exception as e:
            raise Exception(f"Server loop error: {e}")


def start_server(debug_mode=False):
    """Start the server and begin accepting connections."""
    global gamepad_thread_running
    
    # Start gamepad listener thread
    gamepad_thread = threading.Thread(target=gamepad_listener, daemon=True)
    gamepad_thread.start()
    print("Gamepad listener started")
    
    server_socket = None
    conn = None
    
    try:
        server_socket = setup_server_socket()
        conn = wait_for_client(server_socket)
        
        print("Starting server loop...")
        server_loop(conn)
    
    except Exception as e:
        print(f"ERROR: {e}")
    
    finally:
        gamepad_thread_running = False
        
        if conn:
            try:
                conn.close()
            except Exception as e:
                print(f"WARNING: Error closing connection - {e}")
        
        if server_socket:
            try:
                server_socket.close()
            except Exception as e:
                print(f"WARNING: Error closing server socket - {e}")
        
        cv2.destroyAllWindows()
        print("Server shutdown complete")


if __name__ == "__main__":
    debug_mode = len(sys.argv) > 1 and sys.argv[1] == "DEBUG"
    start_server(debug_mode)