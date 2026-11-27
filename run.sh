#!/bin/bash
# ============================================================
#  Helen B Private School Management System
#  Start Script
# ============================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

VENV="$SCRIPT_DIR/venv"
PY="$VENV/bin/python"
PIP="$VENV/bin/pip"

# ── 1. Virtual environment ────────────────────────────────
if [ ! -d "$VENV" ]; then
    echo "[1/5] Creating virtual environment..."
    python3 -m venv "$VENV"
fi

# ── 2. Dependencies ───────────────────────────────────────
if [ ! -f "$VENV/.deps_installed" ]; then
    echo "[2/5] Installing dependencies..."
    "$PIP" install --upgrade pip -q
    "$PIP" install -r requirements.txt -q
    touch "$VENV/.deps_installed"
else
    echo "[2/5] Dependencies already installed."
fi

# ── 3. Database migrations ────────────────────────────────
echo "[3/5] Running migrations..."
"$PY" manage.py migrate --noinput -v 0

# ── 4. Initial data ───────────────────────────────────────
echo "[4/5] Setting up data..."
"$PY" -c "
import os, sys
os.environ['DJANGO_SETTINGS_MODULE'] = 'helenb_school.settings'
import django
django.setup()
from accounts.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(
        username='admin',
        email='admin@helenbschool.com',
        password='HelenB@2024',
        first_name='School',
        last_name='Administrator',
        role='admin'
    )
    print('  Admin user created.')
else:
    print('  Admin user exists.')
"
"$PY" seed_data.py -q 2>/dev/null || "$PY" seed_data.py

# ── 5. Static files ───────────────────────────────────────
echo "[5/5] Collecting static files..."
"$PY" manage.py collectstatic --noinput -v 0

# ── Ready ─────────────────────────────────────────────────
echo ""
echo "╔════════════════════════════════════════════════════╗"
echo "║     HELEN B PRIVATE SCHOOL MANAGEMENT SYSTEM       ║"
echo "║           God's Chosen Vessel                      ║"
echo "╚════════════════════════════════════════════════════╝"
echo ""
echo "  Public Website : http://127.0.0.1:8080/"
echo "  Portal Login   : http://127.0.0.1:8080/accounts/login/"
echo "  Django Admin   : http://127.0.0.1:8080/admin/"
echo ""
echo "  Default Admin Credentials:"
echo "    Username : admin"
echo "    Password : HelenB@2024"
echo ""
echo "  Press Ctrl+C to stop the server."
echo ""

"$PY" manage.py runserver 0.0.0.0:8080
