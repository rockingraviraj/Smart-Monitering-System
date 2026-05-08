@echo off
setlocal

if not exist .env (
  copy .env.example .env > nul
)

if not exist .venv (
  python -m venv .venv
)

call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

cd backend
python run.py
