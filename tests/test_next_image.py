"""Which archived images may come back when nothing fresh is left."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "rotator"))
from next_image import History, recycle


def reactions(*cmds):
    """One image's history: shown at 0, then each reaction a second later."""
    events = [{"ts": 0, "type": "shown", "image": "a.jpg"}]
    return events + [{"ts": ts, "type": "reaction", "cmd": cmd, "image": "a.jpg"}
                     for ts, cmd in enumerate(cmds, 1)]


class Recycling(unittest.TestCase):
    def assertComesBack(self, expected, *cmds):
        self.assertEqual(recycle("", History(reactions(*cmds)), ["a.jpg"]), "a.jpg" if expected else "", cmds)

    def test_a_love_comes_back(self):
        self.assertComesBack(True, "love")
        self.assertComesBack(True, "love", "skip")

    def test_interesting_after_a_love_takes_it_back(self):
        self.assertComesBack(False, "love", "interesting")

    def test_the_last_of_love_and_interesting_counts(self):
        self.assertComesBack(True, "interesting", "love")
        self.assertComesBack(True, "love", "interesting", "love")

    def test_a_meh_or_ban_is_final(self):
        for rejection in ("meh", "ban"):
            self.assertComesBack(False, "love", rejection)
            self.assertComesBack(False, rejection, "love")

    def test_without_a_love_it_stays_in_the_archive(self):
        self.assertComesBack(False)
        self.assertComesBack(False, "skip")

    def test_the_one_seen_longest_ago_goes_first(self):
        events = [e for ts, name in ((5, "new.jpg"), (1, "old.jpg")) for e in (
            {"ts": ts, "type": "shown", "image": name},
            {"ts": ts, "type": "reaction", "cmd": "love", "image": name})]
        self.assertEqual(recycle("", History(events), ["new.jpg", "old.jpg"]), "old.jpg")
        self.assertEqual(recycle("old.jpg", History(events), ["new.jpg", "old.jpg"]), "new.jpg")


if __name__ == "__main__":
    unittest.main()
