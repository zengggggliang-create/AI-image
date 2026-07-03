#!/bin/zsh

DIR="$(cd "$(dirname "$0")" && pwd)"
export PYTHONWARNINGS="ignore"
source "$DIR/.venv/bin/activate"
python "$DIR/app.py"
