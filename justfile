# awe-some-wallpapers. In the monorepo, run these through its root
# (`just in awe-some-wallpapers check`) so they use this project's Nix environment.

# Nothing to install: the scripts use macOS's own Python, and uv fetches what compose.py needs
setup:

# What the wallpapers on this Mac are doing right now
dev:
    bin/wp status

# Lint the shell scripts, and the Python as macOS's own 3.9 reads it
check:
    shellcheck -x -S warning install.sh bin/wp follower/wp rotator/*.sh
    ruff check --isolated --no-cache --select E9,F --target-version py39 rotator follower tests

test:
    python3 -B -m unittest discover -s tests

# Compile the launchd helper, to show that it builds. install.sh builds the real one
build:
    mkdir -p build
    cc -Wall -Werror -O2 -o build/wallpaper-helper helper.c

# Put this checkout live on this Mac: `just install`, or `just install --follower`
install *args:
    ./install.sh {{ args }}
