#!/bin/bash
set -e

# Absolute path to this script's directory (package root)
PKG_PATH="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_PATH="$PKG_PATH/.pvenv"

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_PATH" ]; then
    echo "[perception_pkg] Creating internal virtual environment .pvenv..."
    python3 -m venv --system-site-packages "$VENV_PATH"
fi

# Activate the venv and install dependencies
source "$VENV_PATH/bin/activate"
pip install --upgrade pip
pip install -r "$PKG_PATH/requirements.txt"
