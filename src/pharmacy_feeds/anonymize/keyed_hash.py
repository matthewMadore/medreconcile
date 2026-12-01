"""One-way hashing with a secret key."""

import base64
import hashlib
import hmac

MIN_KEY_LENGTH = 32


class KeyedHash:
    """Turns values into repeatable tokens that cannot be reversed."""

    def __init__(self, key: str) -> None:
        """Set the key."""
        if len(key) < MIN_KEY_LENGTH:
            raise ValueError(f"the key needs at least {MIN_KEY_LENGTH} characters")
        self._key = key.encode()

    def token(self, purpose: str, value: str, length: int) -> str:
        """Return capital letters and digits."""
        return base64.b32encode(self._digest(purpose, value)).decode()[:length]

    def number(self, purpose: str, value: str, limit: int) -> int:
        """Return a number from zero up to, not including, the limit."""
        return int.from_bytes(self._digest(purpose, value)) % limit

    def _digest(self, purpose: str, value: str) -> bytes:
        """Return the keyed hash of a value for one purpose."""
        message = f"{purpose}:{value}".encode()
        return hmac.new(self._key, message, hashlib.sha256).digest()
