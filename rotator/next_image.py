#!/usr/bin/python3
"""Pick the next wallpaper, and name the pool images that are spent.

Never-repeat (the owner's rule): an image shown on any Mac is never picked
again while a fresh one exists. "Shown" means a `shown` event in any machine's
event stream; follower Macs' streams are pulled into ~/.wallpaper-rotator/ by
publish.py before rotate.sh calls this.

Recycling (the owner's exception): when nothing fresh is left, a loved image
comes back from the keeper archive rather than the show holding. It is the
loved image seen longest ago, never one anyone met with meh or ban, or later
called just interesting; it moves back into the pool, and the next rotation
archives it again.

  next_image.py [current]       print "fresh PATH" or "recycled PATH" for the
                                next image, or nothing when there is neither
                                (the current one stays up); consumes the
                                playlist up to the pick
  next_image.py --retire KEEP   print "archive NAME" or "delete NAME" for every
                                pool image already shown somewhere, except KEEP;
                                images someone banned are deleted, the rest go
                                to the keeper archive
  --dry                         leave the playlist untouched

Selection: the first playlist entry that is in the pool with its captioned
copy ready, is not current and was never shown; otherwise a random fresh,
ready pool image.
"""

import random
import sys
from pathlib import Path

BASE = Path.home() / ".wallpaper-rotator"
IMAGES = Path.home() / "Pictures" / "WorldWallpapers"
ARCHIVE = IMAGES / "archive"
PLAYLIST = BASE / "playlist.txt"
sys.path.insert(0, str(BASE))


class History:
    """What the event store says about each image, across every device."""

    def __init__(self, events: list):
        self.last_shown = {}   # image -> when any Mac last put it up
        self.reactions = {}    # image -> every reaction anyone gave it, oldest first
        for e in events:
            image = e.get("image")
            if e.get("type") == "shown":
                self.last_shown[image] = max(e["ts"], self.last_shown.get(image, 0))
            elif e.get("type") == "reaction":
                self.reactions.setdefault(image, []).append(e.get("cmd"))

    @property
    def shown(self) -> set:
        return set(self.last_shown)

    @property
    def banned(self) -> set:
        return {image for image, cmds in self.reactions.items() if "ban" in cmds}

    def recyclable(self, image: str) -> bool:
        """Still loved, and never met with meh or ban by anyone.

        "interesting" after a love takes the love back: it moved you once, not twice.
        """
        cmds = self.reactions.get(image, [])
        verdicts = [cmd for cmd in cmds if cmd in ("love", "interesting")]
        return verdicts[-1:] == ["love"] and not {"meh", "ban"} & set(cmds)


def pool() -> list:
    return sorted(p.name for p in IMAGES.iterdir() if p.suffix.lower() in (".jpg", ".png"))


def pick(current: str, shown: set, dry: bool) -> str:
    """The next fresh image name ("" if none); consumes the playlist prefix.

    Only images whose captioned copy exists are ready: a tick that lands while
    a curation pass is still composing waits rather than showing a bare image.
    """
    lines = PLAYLIST.read_text().split() if PLAYLIST.exists() else []
    in_pool = {name for name in pool() if (IMAGES / ".display" / name).exists()}
    for i, cand in enumerate(lines):
        if cand != current and cand not in shown and cand in in_pool:
            if not dry:
                rest = lines[i + 1:]
                PLAYLIST.write_text("\n".join(rest) + ("\n" if rest else ""))
            return cand
    fresh = [p for p in in_pool if p != current and p not in shown]
    return random.choice(fresh) if fresh else ""


def recycle(current: str, history: History, archived: list) -> str:
    """The recyclable archived image seen longest ago, other than current ("" if none)."""
    loved = [name for name in archived if name != current and history.recyclable(name)]
    return min(loved, key=lambda name: history.last_shown.get(name, 0), default="")


def retire(keep: str, shown: set, banned: set) -> list:
    """(action, name) for each spent pool image other than keep."""
    return [("delete" if name in banned else "archive", name)
            for name in pool() if name in shown and name != keep]


def main() -> None:
    from events import load
    args = [a for a in sys.argv[1:] if a != "--dry"]
    dry = "--dry" in sys.argv
    history = History(load())
    if args[:1] == ["--retire"]:
        keep = Path(args[1]).name if len(args) > 1 else ""
        for action, name in retire(keep, history.shown, history.banned):
            print(action, name)
        return
    current = Path(args[0]).name if args else ""
    name = pick(current, history.shown, dry)
    if name:
        print("fresh", IMAGES / name)
        return
    archived = sorted(p.name for p in ARCHIVE.glob("*.[jp]*g")) if ARCHIVE.is_dir() else []
    name = recycle(current, history, archived)
    if name:
        if not dry:
            (ARCHIVE / name).rename(IMAGES / name)   # back in the pool for its turn
        print("recycled", IMAGES / name)


if __name__ == "__main__":
    main()
