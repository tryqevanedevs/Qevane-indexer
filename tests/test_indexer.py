import sqlite3
import unittest
from indexer import normalize,initialize,store,quantity
class IndexerTest(unittest.TestCase):
    def test_store(self):
        h="0x"+"a"*64
        b=normalize(dict(number="0x2a",timestamp="0x10",gasUsed="0x1",gasLimit="0x2",transactions=[],hash=h,stateRoot=h,receiptsRoot=h))
        with sqlite3.connect(":memory:") as db:
            initialize(db)
            store(db,1,b)
            store(db,1,b)
            self.assertEqual(db.execute("SELECT count(*) FROM blocks").fetchone()[0],1)
        self.assertEqual(b["number"],42)
    def test_bad_quantity(self):
        with self.assertRaises(ValueError):
            quantity("bad")
