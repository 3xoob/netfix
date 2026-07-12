#!/usr/bin/env bash
set -euo pipefail

# NetFix dev bootstrap and runner
# - Creates a venv
# - Installs Django (4.2 LTS by default)
# - Creates and applies migrations
# - Seeds demo data
# - Runs the dev server

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Detect project root (folder that contains manage.py)
if [ -f "$SCRIPT_DIR/manage.py" ]; then
  PROJECT_ROOT="$SCRIPT_DIR"
elif [ -f "$SCRIPT_DIR/../manage.py" ]; then
  PROJECT_ROOT="$SCRIPT_DIR/.."
else
  # Fallback to current working directory if manage.py is there
  if [ -f "manage.py" ]; then
    PROJECT_ROOT="$(pwd)"
  else
    # Last resort: assume script dir
    PROJECT_ROOT="$SCRIPT_DIR"
  fi
fi
cd "$PROJECT_ROOT"

PYTHON_BIN="${PYTHON_BIN:-python3}"
DJANGO_VERSION_SPEC="${DJANGO_VERSION_SPEC:-Django>=4.2,<4.3}"
PORT="${PORT:-8000}"

# (no interactive prompts; simple non-interactive runner)

echo "[netfix] Using Python: $PYTHON_BIN"
echo "[netfix] Project root: $PROJECT_ROOT"
if [ ! -f manage.py ]; then
  echo "[netfix] ERROR: manage.py not found in $PROJECT_ROOT" >&2
  echo "         Run this script from the repo or place it in the repo root or scripts/ folder" >&2
  exit 1
fi

if [ ! -d .venv ]; then
  echo "[netfix] Creating virtualenv (.venv) ..."
  "$PYTHON_BIN" -m venv .venv
fi

source .venv/bin/activate
python -V

echo "[netfix] Upgrading pip ..."
python -m pip install --upgrade pip

if [ -f requirements.txt ]; then
  echo "[netfix] Installing from requirements.txt ..."
  pip install -r requirements.txt || true
fi

echo "[netfix] Ensuring Django ($DJANGO_VERSION_SPEC) ..."
pip install "$DJANGO_VERSION_SPEC"

DB_FILE="${DB_FILE:-db.sqlite3}"
PURGE="${PURGE:-}"

if [ -t 0 ] && [ -z "$PURGE" ]; then
  read -r -p "Reset database (delete $DB_FILE) before migrating? (y/N) [y]: " _pur || true
  _pur=${_pur:-y}
  if [ "$_pur" = "y" ] || [ "$_pur" = "Y" ]; then
    PURGE=1
  else
    PURGE=0
  fi
fi

if [ "${PURGE:-0}" = "1" ]; then
  if [ -f "$DB_FILE" ]; then
    echo "[netfix] Removing existing database $DB_FILE ..."
    rm -f "$DB_FILE"
  fi
fi

echo "[netfix] Making migrations ..."
python manage.py makemigrations users services

echo "[netfix] Applying migrations ..."
python manage.py migrate


echo "[netfix] Seeding demo data (idempotent) ..."
python manage.py seed_demo || true

echo "[netfix] Starting dev server on http://127.0.0.1:$PORT ..."
exec python manage.py runserver 0.0.0.0:$PORT
