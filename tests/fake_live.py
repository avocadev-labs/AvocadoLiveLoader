"""Stands in for Live + AvocadoLoader in the Swift client test: answers with the real protocol module.

Usage: fake_live.py PORT REQUESTS  (serves REQUESTS datagrams, then exits; loads of "Missing/..." are refused)
"""

import pathlib
import socket
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "RemoteScript"))

from AvocadoLoader.protocol import ProtocolError, encode_reply, parse_request  # noqa: E402


def answer(datagram):
    try:
        request = parse_request(datagram)
    except ProtocolError as error:
        return encode_reply("", False, str(error))
    if request.path.startswith("Missing/"):
        return encode_reply(request.id, False, "Not found in the User Library: %s" % request.path)
    return encode_reply(request.id, True, "%s %s %s" % (request.kind, request.target, request.path))


def main(port, requests):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("127.0.0.1", port))
        print("ready", flush=True)
        for _ in range(requests):
            datagram, sender = sock.recvfrom(4096)
            sock.sendto(answer(datagram), sender)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
