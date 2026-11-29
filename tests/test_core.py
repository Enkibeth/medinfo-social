import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from social.core import Store

class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = Store(Path(self.tmp.name)/"test.sqlite")
        self.asset = self.store.asset("Demo","demo.mp4")
        self.due = "2099-01-01T19:00:00+01:00"

    def draft(self):
        return self.store.draft(self.asset,"instagram","Demo",self.due)

    def test_idempotent(self):
        self.assertEqual(self.draft(),self.draft())
        self.assertEqual(len(self.store.posts()),1)
        with self.assertRaises(ValueError):
            self.store.draft(self.asset,"instagram","Changed",self.due)

    def test_requires_approval_and_pause(self):
        p = self.draft()
        self.assertEqual(self.store.tick(self.due),[])
        self.store.transition(p,"approved")
        self.store.pause(True)
        self.assertEqual(self.store.tick(self.due),[])
        self.store.pause(False)
        self.assertEqual(self.store.tick(self.due),[p])
        self.assertEqual(self.store.tick(self.due),[])
        self.assertEqual(self.store.posts()[0]["status"],"simulated")

    def test_cancel(self):
        p = self.draft()
        self.store.transition(p,"cancelled")
        with self.assertRaises(ValueError):
            self.store.transition(p,"approved")
        self.assertEqual(self.store.tick(self.due),[])

    def test_timezone_and_platform(self):
        for platform, due in [("invalid",self.due),("facebook","2099-01-01T19:00:00")]:
            with self.assertRaises(ValueError):
                self.store.draft(self.asset,platform,"Demo",due)
        with self.assertRaises(ValueError):
            self.store.asset("bad","../demo.mp4")

    def test_concurrent_tick(self):
        p = self.draft()
        self.store.transition(p,"approved")
        with ThreadPoolExecutor(max_workers=2) as pool:
            batches = list(pool.map(lambda _: self.store.tick(self.due), range(2)))
        self.assertEqual(sum(batches,[]),[p])

    def test_inbox(self):
        self.store.synthetic_interaction("linkedin","faq")
        self.store.synthetic_interaction("instagram","medical")
        self.store.synthetic_interaction("facebook","faq")
        self.assertEqual([x["routing"] for x in self.store.inbox()].count("human_only"),2)

if __name__ == "__main__":
    unittest.main()
