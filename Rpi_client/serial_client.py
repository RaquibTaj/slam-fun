import argparse
import socket
import struct
import sys
import time
import cv2

HOST = '127.0.0.1'
PORT = 65432
RECONNECT_DELAY = 5
ENCODE_QUALITY = [int(cv2.IMWRITE_JPEG_QUALITY), 80]


def connect_to_server(host: str, port: int) -> socket.socket:
    """Connect to the socket server."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10)
    sock.connect((host, port))
    print(f"INFO: Connected to server at {host}:{port}")
    return sock


def open_video_source(source):
    """Open the video source for capture."""
    capture = cv2.VideoCapture(source)
    if not capture.isOpened():
        raise RuntimeError(f"Failed to open video source: {source}")
    return capture


def encode_frame(frame) -> bytes:
    """Encode a frame as JPEG bytes."""
    success, encoded = cv2.imencode('.jpg', frame, ENCODE_QUALITY)
    if not success:
        raise RuntimeError("Failed to encode frame")
    return encoded.tobytes()


def send_frame(sock: socket.socket, frame_bytes: bytes) -> None:
    """Send a single encoded frame over the socket."""
    size = struct.pack('Q', len(frame_bytes))
    sock.sendall(size + frame_bytes)


def create_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='Pi socket client for sending frames to the server')
    parser.add_argument('--host', default=HOST, help='Server host to connect to')
    parser.add_argument('--port', type=int, default=PORT, help='Server port to connect to')
    parser.add_argument('--source', default=0, help='Video source index or image file path')
    parser.add_argument('--fps', type=float, default=10.0, help='Frame send rate in frames per second')
    return parser


def parse_source(source_value):
    try:
        return int(source_value)
    except ValueError:
        return source_value


def run_client(host: str, port: int, source, fps: float):
    """Connect to the server and stream frames until stopped."""
    while True:
        sock = None
        capture = None

        try:
            sock = connect_to_server(host, port)
            capture = open_video_source(source)
            interval = 1.0 / max(fps, 1.0)

            while True:
                ret, frame = capture.read()
                if not ret:
                    raise RuntimeError('Failed to read frame from video source')

                frame_bytes = encode_frame(frame)
                send_frame(sock, frame_bytes)
                time.sleep(interval)

        except KeyboardInterrupt:
            print('\nINFO: Interrupted by user')
            break
        except Exception as exc:
            print(f"ERROR: {exc}")
            print(f"INFO: Reconnecting in {RECONNECT_DELAY} seconds...")
            time.sleep(RECONNECT_DELAY)
        finally:
            if capture is not None:
                capture.release()
            if sock is not None:
                sock.close()


def main():
    parser = create_arg_parser()
    args = parser.parse_args()
    source = parse_source(args.source)
    run_client(args.host, args.port, source, args.fps)


if __name__ == '__main__':
    main()
