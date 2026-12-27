awe-some-wallpapers keeps a Mac's desktop and lock screen on awe-inspiring pictures, curated by headless Claude. `README.md` explains how it works.

## Where it lives

The source is `tools/awe-some-wallpapers` in Arnav's private `home` monorepo. github.com/arnavw/awe-some-wallpapers is a public copy: every push to the monorepo's `main` that changes this folder publishes it there as one commit.

- **Everything in this folder is public**, and so is the title of every pull request that changes it. Change this folder in a pull request of its own.
- Never merge or push on the public repo. Its next publish would refuse to run. Apply an outside pull request here instead: from the monorepo root, `curl -L <pull request URL>.patch | git am --directory=tools/awe-some-wallpapers`. Once that is merged and published, close the original with thanks.

## What stays out

Everything personal lives on the Mac, never here: `~/.wallpaper-rotator` (reactions, `taste.md`, `config.json` with its API keys, logs) and `~/Pictures/WorldWallpapers` (the pictures). `rotator/taste.seed.md` and `config.example.json` are the public starting points.

## Commands

From the monorepo root:

- `just in awe-some-wallpapers check`: lint the shell and Python.
- `just in awe-some-wallpapers test`: run the tests. They read no personal state.
- `just in awe-some-wallpapers build`: compile the launchd helper.
- `just in awe-some-wallpapers dev`: what this Mac's wallpapers are doing (`wp status`).
- `just in awe-some-wallpapers install`: put this checkout live on this Mac. Merging does not; run it after a merge, on the Mac.

## Rules

- `rotator/` and `follower/` run on macOS's own Python 3.9 with no packages. Only `compose.py` and `refine.py` run through uv.
- The event log is append-only. Fix a mistake with a `correction` event (`wp undo`), never by editing a line.
- Never rebuild `~/.local/bin/wallpaper-helper`: macOS ties its Full Disk Access to that exact file.
- API keys go in through `wp key <source>`, which reads them from a hidden prompt.
