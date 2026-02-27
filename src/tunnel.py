"""HTTPS tunneling implementation using CONNECT method."""

import socket
import select
from typing import Dict, Tuple


def tunnel_traffic(client_socket: socket.socket, target_socket: socket.socket,
                  timeout: float, buffer_size: int) -> Dict[str, int]:
    """Tunnel traffic bi-directionally between client and target."""
    client_socket.settimeout(timeout)
    target_socket.settimeout(timeout)

    sockets = [client_socket, target_socket]
    bytes_forwarded = {'client_to_target': 0, 'target_to_client': 0}

    try:
        while True:
            readable, _, exceptional = select.select(sockets, [], sockets, timeout)

            if not readable or exceptional:
                break

            for sock in readable:
                try:
                    data = sock.recv(buffer_size)
                    if not data:
                        return bytes_forwarded

                    if sock is client_socket:
                        target_socket.sendall(data)
                        bytes_forwarded['client_to_target'] += len(data)
                    else:
                        client_socket.sendall(data)
                        bytes_forwarded['target_to_client'] += len(data)
                except socket.error:
                    return bytes_forwarded
    except Exception:
        pass

    return bytes_forwarded


def handle_connect(client_socket: socket.socket, client_address: Tuple,
                  host: str, port: int, forbidden_hosts: set,
                  config, logger) -> None:
    """Handle CONNECT method for HTTPS tunneling."""
    from src.network import connect_to_target, send_error_response
    from src.filters import is_blocked

    client_ip = client_address[0]
    url = f"https://{host}:{port}"

    logger.info(f"CONNECT request from {client_ip} to {host}:{port}")

    if is_blocked(host, forbidden_hosts):
        logger.info(f"Blocked domain: {host}")
        send_error_response(client_socket, 403, "Forbidden", f"Access denied: {host}")
        return

    target_socket = connect_to_target(host, port, config.socket_timeout)
    if not target_socket:
        logger.error(f"Failed to connect to {host}:{port}")
        send_error_response(client_socket, 502, "Bad Gateway",
                          f"Cannot connect to {host}:{port}")
        return

    try:
        client_socket.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
    except Exception as e:
        logger.error(f"Failed to send CONNECT response: {e}")
        target_socket.close()
        return

    bytes_forwarded = tunnel_traffic(client_socket, target_socket,
                                     config.tunnel_timeout, config.buffer_size)
    total_bytes = sum(bytes_forwarded.values())

    logger.info(f"HTTPS tunnel closed: {host}:{port}, {total_bytes} bytes")
    target_socket.close()
