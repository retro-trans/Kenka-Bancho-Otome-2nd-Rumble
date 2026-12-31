"""Read-only tests against the known original PKG header plus small synthetic inputs."""
from pathlib import Path
import json
import struct
import tempfile
import unittest
from unittest.mock import patch

import inventory
import strip_jp
import title


class TitleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = title.source()
        cls.rows = json.loads((title.WORK/"translation/en/title.en.json").read_text(encoding="utf-8"))

    def test_round_trip(self):
        records = title.extract(self.data)
        self.assertEqual(title.rebuild(self.data, [dict(r, en=r["jp"]) for r in records]), self.data)
        rebuilt = title.rebuild(self.data, self.rows)
        mutable = set()
        for key in title.FIELDS:
            _, length, p, n = title.parse(self.data)[key]
            mutable.update(range(length, length+4))
            mutable.update(range(p,p+n))
        self.assertEqual(len(rebuilt),len(self.data))
        self.assertTrue(all(i in mutable or a == b for i,(a,b) in enumerate(zip(self.data,rebuilt))))
        self.assertEqual(title.parse(rebuilt)["TITLE"][0], "Kenka Bancho Otome 2nd Rumble!!")

    def test_invalid_translation(self):
        for change in ({"source_sha256":"0"*64}, {"en":"a"*52}, {"en":"\u3042"*18},
                       {"en":"a\0b"}, {"en":""}, {"id":"sfo.TITLE"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                title.rebuild(self.data, [dict(self.rows[0], **change), self.rows[1]])

    def test_invalid_index(self):
        _, length, _, _ = title.parse(self.data)["STITLE"]
        for field, bad in ((8,0), (12,0xffffffff), (16,5000), (length,53), (length+8,0x29c)):
            damaged = bytearray(self.data)
            struct.pack_into("<I",damaged,field,bad)
            with self.subTest(field=field), self.assertRaises(ValueError):
                title.parse(damaged)

    def test_export(self):
        test_row = dict(self.rows[0], jp="local", notes="local")
        self.assertEqual(strip_jp.export([test_row]), self.rows[:1])
        with self.assertRaises(ValueError):
            strip_jp.export([dict(test_row,en="\u3042")])

    def test_scan(self):
        labels = inventory.needles(inventory.glossary())
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root/"test.sfo"
            path.write_bytes(self.data)
            with patch.object(inventory,"CHUNK",17):
                hits = inventory.scan(path, root, labels)["matches"]
            row = next(r for r in hits if r["term"] == self.rows[0]["en"])
            self.assertEqual(row["possible_encodings"],["utf-8"])
            self.assertEqual(row["first_offsets"],[0x468,0x49c])
            self.assertEqual(row["count"],2)
            for enc in inventory.ENCODINGS:
                path.write_bytes(b"x"*7 + "\u6b63\u9580".encode(enc))
                with patch.object(inventory,"CHUNK",8):
                    hit = inventory.scan(path,root,labels)["matches"][0]
                self.assertEqual(hit["possible_encodings"],[enc])
                self.assertEqual(hit["first_offsets"],[7])
        self.assertEqual(inventory.needles({"A":"query"})[b"A"][1],["utf-8","cp932"])


if __name__ == "__main__":
    unittest.main()
