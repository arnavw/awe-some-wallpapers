awe-some-wallpapers keeps a Mac's desktop and lock screen on awe-inspiring pictures, curated by headless Claude. `README.md` explains how it works.

## What stays out

Everything personal lives on the Mac, never here: `~/.wallpaper-rotator` (reactions, `taste.md`, `config.json` with its API keys, logs) and `~/Pictures/WorldWallpapers` (the pictures). `rotator/taste.seed.md` and `config.example.json` are the public starting points.

## Commands

- `just check`: lint the shell and Python.
- `just test`: run the tests. They read no personal state.
- `just build`: compile the launchd helper.
- `just dev`: what this Mac's wallpapers are doing (`wp status`).
- `just install`: put this checkout live on this Mac.

## Rules

- `rotator/` and `follower/` run on macOS's own Python 3.9 with no packages. Only `compose.py` and `refine.py` run through uv.
- The event log is append-only. Fix a mistake with a `correction` event (`wp undo`), never by editing a line.
- Never rebuild `~/.local/bin/wallpaper-helper`: macOS ties its Full Disk Access to that exact file.
- API keys go in through `wp key <source>`, which reads them from a hidden prompt.
