"""Test suite for the forward proxy server."""

import socket
import time
import os


class ProxyTester:
    def __init__(self, proxy_host='localhost', proxy_port=8080):
        self.proxy_host = proxy_host
        self.proxy_port = proxy_port
        self.passed = 0
        self.failed = 0

    def test_http_request(self):
        """Test basic HTTP request forwarding."""
        print("Testing HTTP request... ", end='')
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5.0)
            sock.connect((self.proxy_host, self.proxy_port))

            request = (
                "GET http://example.com/ HTTP/1.1\r\n"
                "Host: example.com\r\n"
                "Connection: close\r\n"
                "\r\n"
            )
            sock.sendall(request.encode('utf-8'))

            response = b""
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk

            sock.close()

            if b"HTTP/1.1 200" in response and b"Example Domain" in response:
                print("PASS")
                self.passed += 1
                return True
            else:
                print("FAIL")
                self.failed += 1
                return False

        except Exception as e:
            print(f"FAIL ({e})")
            self.failed += 1
            return False

    def test_https_connect(self):
        """Test HTTPS CONNECT method."""
        print("Testing HTTPS CONNECT... ", end='')
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5.0)
            sock.connect((self.proxy_host, self.proxy_port))

            connect_request = (
                "CONNECT example.com:443 HTTP/1.1\r\n"
                "Host: example.com:443\r\n"
                "\r\n"
            )
            sock.sendall(connect_request.encode('utf-8'))

            response = sock.recv(4096)
            sock.close()

            if b"200 Connection Established" in response:
                print("PASS")
                self.passed += 1
                return True
            else:
                print("FAIL")
                self.failed += 1
                return False

        except Exception as e:
            print(f"FAIL ({e})")
            self.failed += 1
            return False

    def test_invalid_request(self):
        """Test handling of malformed requests."""
        print("Testing invalid request handling... ", end='')
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5.0)
            sock.connect((self.proxy_host, self.proxy_port))

            invalid_request = "INVALID REQUEST\r\n\r\n"
            sock.sendall(invalid_request.encode('utf-8'))

            response = sock.recv(4096)
            sock.close()

            if b"400 Bad Request" in response:
                print("PASS")
                self.passed += 1
                return True
            else:
                print("FAIL")
                self.failed += 1
                return False

        except Exception as e:
            print(f"FAIL ({e})")
            self.failed += 1
            return False

    def run_tests(self):
        """Run all tests."""
        print("\nForward Proxy Test Suite")
        print("=" * 60)
        print(f"Testing proxy at {self.proxy_host}:{self.proxy_port}\n")

        self.test_http_request()
        self.test_https_connect()
        self.test_invalid_request()

        print("\n" + "=" * 60)
        print(f"Results: {self.passed} passed, {self.failed} failed")
        print("=" * 60 + "\n")

        return self.failed == 0


def main():
    import sys
    import argparse

    parser = argparse.ArgumentParser(description='Test the forward proxy server')
    parser.add_argument('--host', default='localhost', help='Proxy host')
    parser.add_argument('--port', type=int, default=8080, help='Proxy port')

    args = parser.parse_args()

    tester = ProxyTester(args.host, args.port)
    success = tester.run_tests()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
