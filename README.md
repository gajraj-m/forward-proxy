# Forward Proxy

A simple HTTP/HTTPS forward proxy server in Python.

## Features

- HTTP request forwarding (GET, POST, etc.)
- HTTPS tunneling via CONNECT method
- Domain blocking
- Content filtering for HTTP traffic
- Request logging

## Installation

Requires Python 3.6+. No external dependencies.

```bash
git clone <repository>
cd forward-proxy
```

## Usage

Start the proxy:

```bash
python3 proxy.py --port 8080
```

Use with curl:

```bash
# HTTP
curl --proxy http://localhost:8080 http://example.com

# HTTPS
curl --proxy http://localhost:8080 https://example.com
```

Configure browser to use `localhost:8080` as HTTP proxy.

## Configuration

Create text files in the project root:

**forbidden-hosts.txt** - Block domains (one per line):
```
facebook.com
twitter.com
```

**banned-words.txt** - Filter HTTP content (one keyword per line):
```
gambling
casino
```

Note: Content filtering only works for HTTP. HTTPS content is encrypted.

## Testing

```bash
# Run test suite
python3 tests/test_proxy.py --port 8080
```

## Project Structure

```
forward-proxy/
├── proxy.py              # Main entry point
├── src/
│   ├── config.py         # Configuration
│   ├── filters.py        # Domain/content filtering
│   ├── http_parser.py    # HTTP parsing
│   ├── http_handler.py   # HTTP request handling
│   ├── network.py        # Socket operations
│   └── tunnel.py         # HTTPS tunneling
└── tests/
    └── test_proxy.py     # Test suite
```

## Implementation Details

**HTTP Flow:**
- Client sends request to proxy
- Proxy parses and forwards to target server
- Proxy checks domain blocking
- Proxy reads response
- Proxy checks content filtering
- Proxy forwards response to client

**HTTPS Flow:**
- Client sends CONNECT request
- Proxy checks domain blocking
- Proxy connects to target server
- Proxy sends "200 Connection Established"
- Proxy tunnels encrypted data bi-directionally

## Limitations

- Single-threaded (one connection at a time)
- No caching
- No authentication
- HTTP/1.1 only
- Cannot inspect HTTPS content (encrypted end-to-end)

## License

MIT
