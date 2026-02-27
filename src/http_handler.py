"""HTTP request handling."""

import socket
from typing import Tuple


def handle_http_request(client_socket: socket.socket, client_address: Tuple,
                       method: str, url: str, version: str, request_data: bytes,
                       forbidden_hosts: set, banned_words: set, config, logger) -> None:
    """Handle regular HTTP request (GET, POST, etc.)."""
    from src.http_parser import parse_url, parse_headers, reconstruct_request, extract_status_code
    from src.network import connect_to_target, read_response, send_error_response
    from src.filters import is_blocked, contains_banned_content

    client_ip = client_address[0]

    url_parts = parse_url(url)
    if not url_parts or not url_parts['host']:
        send_error_response(client_socket, 400, "Bad Request", "Invalid URL")
        return

    host = url_parts['host']
    port = url_parts['port']
    path = url_parts['path']

    logger.info(f"{method} request from {client_ip} to {url}")

    if is_blocked(host, forbidden_hosts):
        logger.info(f"Blocked domain: {host}")
        send_error_response(client_socket, 403, "Forbidden", f"Access denied: {host}")
        return

    headers = parse_headers(request_data)

    target_socket = connect_to_target(host, port, config.socket_timeout)
    if not target_socket:
        logger.error(f"Failed to connect to {host}:{port}")
        send_error_response(client_socket, 502, "Bad Gateway",
                          f"Cannot connect to {host}:{port}")
        return

    new_request = reconstruct_request(method, path, version, headers, client_ip)

    try:
        target_socket.sendall(new_request.encode('utf-8'))
    except Exception as e:
        logger.error(f"Failed to forward request: {e}")
        target_socket.close()
        send_error_response(client_socket, 502, "Bad Gateway", "Failed to forward request")
        return

    result = read_response(target_socket, config.buffer_size)
    if not result:
        logger.error(f"Failed to read response from {host}")
        target_socket.close()
        send_error_response(client_socket, 502, "Bad Gateway", "Failed to read response")
        return

    response_headers, response_body = result
    status_code = extract_status_code(response_headers)

    if contains_banned_content(response_body, banned_words, config.max_scan_size):
        logger.info(f"Blocked content from {url}")
        target_socket.close()
        send_error_response(client_socket, 403, "Forbidden", "Content not allowed")
        return

    try:
        client_socket.sendall(response_headers + response_body)
        logger.info(f"Completed: {url} [{status_code}]")
    except Exception as e:
        logger.error(f"Failed to forward response: {e}")

    target_socket.close()
