#!/bin/bash

# Shared installation script

# Determine the directory where this script is located
DOTFILES_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[Install] Delegating to bin/dotfile install..."
"$DOTFILES_ROOT/bin/dotfile" install
