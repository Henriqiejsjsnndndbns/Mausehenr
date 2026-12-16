#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 não encontrado. Instale com: sudo apt install python3"
  exit 1
fi
exec python3 mouse_web_kali.py
