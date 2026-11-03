import json
import unittest

from AvocadoLoader.protocol import ProtocolError, encode_reply, parse_request


def datagram(**fields):
    return json.dumps(fields).encode("utf-8")


class ParseRequestTests(unittest.TestCase):
    def test_load_request(self):
        request = parse_request(datagram(id="1", op="load", path="Presets/A/B.amxd", kind="audio", target="selected"))
        self.assertEqual((request.path, request.kind, request.target), ("Presets/A/B.amxd", "audio", "selected"))

    def test_ping_needs_no_path(self):
        self.assertEqual(parse_request(datagram(id="7", op="ping")).op, "ping")

    def test_rejects_bad_input(self):
        bad = [
            b"\xff",
            b"[]",
            b"not json",
            datagram(op="load"),
            datagram(id="1", op="delete"),
            datagram(id="1", op="load", path="P.amxd", kind="instrument", target="new"),
            datagram(id="1", op="load", path="/etc/P.amxd", kind="midi", target="new"),
            datagram(id="1", op="load", path="Presets/../x.amxd", kind="midi", target="new"),
        ]
        for raw in bad:
            with self.subTest(raw=raw), self.assertRaises(ProtocolError):
                parse_request(raw)

    def test_reply_round_trip(self):
        self.assertEqual(json.loads(encode_reply("9", False, "nope")), {"id": "9", "ok": False, "message": "nope"})


if __name__ == "__main__":
    unittest.main()
