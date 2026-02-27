#!/usr/bin/env python3
"""
Forward HTTP/HTTPS Proxy Server

A forward proxy that supports HTTP request forwarding and HTTPS tunneling.
"""

import socket
import logging
import sys
import argparse
from typing import Tuple, Set

from src.config import ProxyConfig
from src.filters import load_list_from_file
from src.network import read_until_delimiter, send_error_response
from src.http_parser import parse_request_line
from src.http_handler import handle_http_request
from src.tunnel import handle_connect


class ProxyServer:
    """Forward proxy server with HTTP and HTTPS support."""

    def __init__(self, config: ProxyConfig):
        self.config = config
        self.forbidden_hosts: Set[str] = set()
        self.banned_words: Set[str] = set()
        self.logger = self._setup_logging()
        self.server_socket = None

    def _setup_logging(self) -> logging.Logger:
        """Configure logging to both file and console."""
        logger = logging.getLogger('ForwardProxy')
        logger.setLevel(logging.INFO)

        formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        file_handler = logging.FileHandler(self.config.log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        return logger

    def load_configuration(self) -> None:
        """Load forbidden hosts and banned words from configuration files."""
        self.forbidden_hosts = load_list_from_file(self.config.forbidden_hosts_file)
        self.logger.info(f"Loaded {len(self.forbidden_hosts)} forbidden hosts")

        self.banned_words = load_list_from_file(self.config.banned_words_file)
        self.logger.info(f"Loaded {len(self.banned_words)} banned words")

    def handle_client(self, client_socket: socket.socket, client_address: Tuple) -> None:
        """Handle a client connection."""
        try:
            client_socket.settimeout(self.config.socket_timeout)

            request_data = read_until_delimiter(client_socket, b"\r\n\r\n",
                                               self.config.max_header_size)
            if not request_data:
                return

            request_text = request_data.decode('utf-8', errors='ignore')
            lines = request_text.split('\r\n')
            request_line = lines[0]

            parsed = parse_request_line(request_line)
            if not parsed:
                send_error_response(client_socket, 400, "Bad Request", "Malformed request")
                return

            method, url, version = parsed

            if method == "CONNECT":
                if ':' in url:
                    host, port_str = url.rsplit(':', 1)
                    try:
                        port = int(port_str)
                    except ValueError:
                        send_error_response(client_socket, 400, "Bad Request", "Invalid port")
                        return
                else:
                    host = url
                    port = 443

                handle_connect(client_socket, client_address, host, port,
                             self.forbidden_hosts, self.config, self.logger)
            else:
                handle_http_request(client_socket, client_address, method, url, version,
                                  request_data, self.forbidden_hosts, self.banned_words,
                                  self.config, self.logger)

        except Exception as e:
            self.logger.error(f"Error handling client {client_address}: {e}")
        finally:
            try:
                client_socket.close()
            except Exception:
                pass

    def start(self) -> None:
        """Start the proxy server."""
        self.load_configuration()

        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            self.server_socket.bind((self.config.host, self.config.port))
            self.server_socket.listen(5)

            self.logger.info(f"Proxy server started on {self.config.host or '*'}:{self.config.port}")
            self.logger.info("HTTP and HTTPS (CONNECT) support enabled")

            while True:
                client_socket, client_address = self.server_socket.accept()
                self.handle_client(client_socket, client_address)

        except KeyboardInterrupt:
            self.logger.info("Shutting down proxy server")
        except Exception as e:
            self.logger.error(f"Server error: {e}")
        finally:
            if self.server_socket:
                self.server_socket.close()
            self.logger.info("Proxy server stopped")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Forward HTTP/HTTPS Proxy Server')
    parser.add_argument('--host', type=str, default='',
                       help='Host to bind to (default: all interfaces)')
    parser.add_argument('--port', type=int, default=8080,
                       help='Port to listen on (default: 8080)')

    args = parser.parse_args()

    config = ProxyConfig(host=args.host, port=args.port)
    server = ProxyServer(config)
    server.start()


if __name__ == '__main__':
    main()
