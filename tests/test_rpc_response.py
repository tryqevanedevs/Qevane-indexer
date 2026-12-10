import unittest
from indexer import parse_rpc_response

class ResponseTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_rpc_response(b'{"jsonrpc":"2.0","id":1,"result":"0x1"}'), "0x1")
    def test_invalid(self):
        for raw in (b'[]', b'{"id":1,"result":1}', b'{"jsonrpc":"2.0","id":true,"result":1}', b'{"jsonrpc":"2.0","id":2,"result":1}', b'{"jsonrpc":"2.0","id":1,"error":{},"result":1}'):
            with self.assertRaises(RuntimeError):
                parse_rpc_response(raw)
    def test_limit(self):
        with self.assertRaises(ValueError):
            parse_rpc_response(b'x' * 8_000_001)
