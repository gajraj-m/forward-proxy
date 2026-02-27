"""HTTP request and response parsing utilities."""

from typing import Optional, Tuple, Dict


def parse_request_line(request_line: str) -> Optional[Tuple[str, str, str]]:
    """Parse HTTP request line into method, URL, and version."""
    parts = request_line.split(' ')
    if len(parts) != 3:
        return None
    return tuple(parts)


def parse_url(url: str) -> Optional[Dict[str, any]]:
    """Parse URL to extract protocol, host, port, and path."""
    result = {
        'protocol': None,
        'host': None,
        'port': None,
        'path': '/'
    }

    if url.startswith('http://'):
        result['protocol'] = 'http'
        result['port'] = 80
        url = url[7:]
    elif url.startswith('https://'):
        result['protocol'] = 'https'
        result['port'] = 443
        url = url[8:]
    else:
        result['path'] = url if url else '/'
        return result

    if '/' in url:
        host_part, path_part = url.split('/', 1)
        result['path'] = '/' + path_part
    else:
        host_part = url
        result['path'] = '/'

    if ':' in host_part:
        host, port_str = host_part.rsplit(':', 1)
        try:
            result['port'] = int(port_str)
        except ValueError:
            return None
        result['host'] = host
    else:
        result['host'] = host_part

    return result if result['host'] else None


def parse_headers(data: bytes) -> Dict[str, str]:
    """Parse HTTP headers into a dictionary."""
    headers = {}
    try:
        text = data.decode('utf-8', errors='ignore')
        lines = text.split('\r\n')
        for line in lines[1:]:
            if not line:
                break
            if ':' in line:
                name, value = line.split(':', 1)
                headers[name.strip()] = value.strip()
    except Exception:
        pass
    return headers


def reconstruct_request(method: str, path: str, version: str,
                       headers: Dict[str, str], client_ip: str) -> str:
    """Reconstruct HTTP request for forwarding to target server."""
    hop_by_hop = {'Proxy-Connection', 'Proxy-Authenticate',
                 'Proxy-Authorization', 'Connection'}

    request_line = f"{method} {path} {version}\r\n"
    header_lines = ""

    for name, value in headers.items():
        if name not in hop_by_hop:
            header_lines += f"{name}: {value}\r\n"

    header_lines += f"X-Forwarded-For: {client_ip}\r\n"
    header_lines += "Connection: close\r\n"
    header_lines += "\r\n"

    return request_line + header_lines


def extract_status_code(response_headers: bytes) -> int:
    """Extract HTTP status code from response headers."""
    try:
        first_line = response_headers.split(b'\r\n')[0].decode('utf-8', errors='ignore')
        parts = first_line.split(' ')
        if len(parts) >= 2:
            return int(parts[1])
    except Exception:
        pass
    return 0
