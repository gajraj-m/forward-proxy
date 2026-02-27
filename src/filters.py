"""Content filtering and domain blocking logic."""

from typing import Set


def load_list_from_file(filename: str) -> Set[str]:
    """Load a set of strings from a file, ignoring comments and empty lines."""
    items = set()
    try:
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    items.add(line.lower())
    except FileNotFoundError:
        pass
    except Exception:
        pass
    return items


def is_blocked(host: str, forbidden_hosts: Set[str]) -> bool:
    """Check if a hostname is in the blocked list."""
    normalized = host.lower()
    if ':' in normalized:
        normalized = normalized.split(':')[0]

    if normalized in forbidden_hosts:
        return True

    for forbidden in forbidden_hosts:
        if normalized.endswith('.' + forbidden):
            return True

    return False


def contains_banned_content(response_body: bytes, banned_words: Set[str],
                           max_scan_size: int) -> bool:
    """Check if response body contains any banned words."""
    if len(response_body) > max_scan_size:
        return False

    try:
        text = response_body.decode('utf-8', errors='ignore').lower()
    except Exception:
        return False

    return any(word in text for word in banned_words)
