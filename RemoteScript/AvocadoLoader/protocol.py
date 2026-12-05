"""Wire format between the menu bar apps and the AvocadoLoader Remote Script.

One JSON object per UDP datagram on 127.0.0.1:PORT; the reply goes back to the sender's address.
Request: {"id": str, "op": "ping" | "load", "path": str, "kind": "midi" | "audio", "target": "new" | "selected"}
Reply:   {"id": str, "ok": bool, "message": str}
"""

import json
from dataclasses import dataclass

PORT = 47500
OPS = ("ping", "load")
KINDS = ("midi", "audio")
TARGETS = ("new", "selected")


class ProtocolError(ValueError):
    """A datagram that is not a valid request."""


@dataclass(frozen=True)
class Request:
    id: str
    op: str
    path: str = ""
    kind: str = "midi"
    target: str = "new"


def parse_request(datagram):
    """Validates one datagram.

    datagram: raw bytes from the socket.
    Returns a Request; raises ProtocolError when anything is missing or out of range.
    """
    try:
        fields = json.loads(datagram.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as error:
        raise ProtocolError("not JSON: %s" % error) from error
    if not isinstance(fields, dict):
        raise ProtocolError("request must be a JSON object")
    request_id = _text(fields, "id")
    op = _choice(fields, "op", OPS)
    if op == "ping":
        return Request(id=request_id, op=op)
    path = _text(fields, "path")
    if path.startswith("/") or ".." in path.split("/"):
        raise ProtocolError("path must be relative to the User Library")
    return Request(
        id=request_id, op=op, path=path, kind=_choice(fields, "kind", KINDS), target=_choice(fields, "target", TARGETS)
    )


def encode_reply(request_id, ok, message):
    """Builds the reply datagram.

    request_id: id of the request being answered ("" when it could not be parsed).
    ok: whether the request succeeded.
    message: human-readable result, shown by the app on failure.
    Returns UTF-8 bytes.
    """
    return json.dumps({"id": request_id, "ok": ok, "message": message}).encode("utf-8")


def _text(fields, key):
    value = fields.get(key)
    if not isinstance(value, str) or not value:
        raise ProtocolError("missing %s" % key)
    return value


def _choice(fields, key, allowed):
    value = _text(fields, key)
    if value not in allowed:
        raise ProtocolError("%s must be one of %s" % (key, ", ".join(allowed)))
    return value
