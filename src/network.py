"""Socket operations and connection handling."""

import socket
from typing import Optional, Tuple


def read_until_delimiter(sock: socket.socket, delimiter: bytes = b"\r\n\r\n",
                        max_size: int = 100000) -> Optional[bytes]:
    """Read from socket until delimiter is found."""
    data = b""
    while delimiter not in data:
        try:
            chunk = sock.recv(4096)
            if not chunk:
                return None
            data += chunk
            if len(data) > max_size:
                return None
        except socket.timeout:
            return None
        except Exception:
            return None
    return data


def connect_to_target(host: str, port: int, timeout: float) -> Optional[socket.socket]:
    """Establish connection to target server."""
    try:
        socket.gethostbyname(host)
    except socket.gaierror:
        return None

    target_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    target_socket.settimeout(timeout)

    try:
        target_socket.connect((host, port))
        return target_socket
    except Exception:
        target_socket.close()
        return None


def read_response(target_socket: socket.socket, buffer_size: int) -> Optional[Tuple[bytes, bytes]]:
    """Read complete HTTP response from target server."""
    response_headers = read_until_delimiter(target_socket)
    if not response_headers:
        return None

    response_body = b""
    while True:
        try:
            chunk = target_socket.recv(buffer_size)
            if not chunk:
                break
            response_body += chunk
        except socket.timeout:
            break
        except Exception:
            break

    return response_headers, response_body


def send_error_response(client_socket: socket.socket, status_code: int,
                       status_text: str, message: str) -> None:
    """Send an HTTP error response to the client."""
    response = (
        f"HTTP/1.1 {status_code} {status_text}\r\n"
        f"Content-Type: text/plain\r\n"
        f"Content-Length: {len(message)}\r\n"
        f"Connection: close\r\n"
        f"\r\n"
        f"{message}"
    )
    try:
        client_socket.sendall(response.encode('utf-8'))
    except Exception:
        pass
