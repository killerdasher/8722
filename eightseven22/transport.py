"""Read a bounded HTTP response body from a caller-selected connection."""

import time
from http.client import HTTPResponse


def read_body(response: HTTPResponse, *, max_bytes: int, seconds: float) -> bytes:
    data = bytearray()
    deadline = time.monotonic() + seconds
    while len(data) <= max_bytes and time.monotonic() < deadline:
        chunk = response.read1(min(8192, max_bytes + 1 - len(data)))
        if not chunk:
            return bytes(data)
        data.extend(chunk)
    raise ValueError("response exceeded resource limits")
