import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import contact

CLI = [sys.executable, str(Path(__file__).with_name("contact.py").absolute()), "--state"]


class ContactTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cwd = Path(folder.name)

    def cli(self, *args):
        return json.loads(subprocess.check_output([*CLI, *args], cwd=self.cwd, timeout=15))

    def test_separate_processes(self):
        receiver = self.cli("a", "init")["id"]
        sender = self.cli("b", "init")["id"]
        self.assertNotEqual(sender, receiver)
        self.assertEqual(self.cli("b", "find", "translation"), [])
        with subprocess.Popen([*CLI, "a", "listen", "translation"], cwd=self.cwd,
                              stdout=subprocess.PIPE, text=True) as peer:
            try:
                self.assertEqual(json.loads(peer.stdout.readline())["listed"], receiver)
                by_tag = self.cli("b", "find", "translation")
                self.assertEqual(by_tag[0]["sender"], receiver)
                self.assertEqual(by_tag, self.cli("b", "find", receiver))
                self.assertEqual(self.cli("b", "hello", "translation"), {"receipt_from": receiver})
                self.assertEqual(peer.wait(timeout=5), 0)
                self.assertEqual(json.loads(peer.stdout.readline()), {"received_from": sender})
            finally:
                if peer.poll() is None:
                    peer.kill()
        self.assertEqual(self.cli("b", "find", receiver), [])

    def test_no_overwrite(self):
        path = self.cwd / "key"
        contact.create(path)
        with self.assertRaises(FileExistsError):
            contact.create(path)

    def test_validation(self):
        key = contact.PrivateKey.generate(algorithm=contact.AsymmetricAlgorithms.ECC)
        record = contact.sign(key, "listing", tag="test", port=12345, lease="abc")
        contact.card(record)
        with patch("contact.time.time", return_value=record["body"]["expires"]):
            with self.assertRaises(ValueError):
                contact.card(record)
        for change in (dict(tag="other"), dict(sender="someone-else"), dict(port=4444)):
            changed = dict(record, body=dict(record["body"], **change))
            with self.assertRaises(ValueError):
                contact.card(changed)


if __name__ == "__main__":
    unittest.main()
