"""Configuration management for the proxy server."""

class ProxyConfig:
    """Proxy server configuration."""

    def __init__(self, host: str = '', port: int = 8080):
        self.host = host
        self.port = port
        self.forbidden_hosts_file = 'forbidden-hosts.txt'
        self.banned_words_file = 'banned-words.txt'
        self.log_file = 'proxy.log'
        self.max_header_size = 100000
        self.max_scan_size = 10 * 1024 * 1024  # 10MB
        self.buffer_size = 8192
        self.socket_timeout = 30.0
        self.tunnel_timeout = 60.0
