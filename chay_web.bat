@echo off
rem Chay web he chuyen gia chan doan dich hai ca phe
cd /d "%~dp0"
python -m streamlit run app\streamlit_app.py
