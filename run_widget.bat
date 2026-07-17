@echo off
title Widget Launcher
echo Mencoba menjalankan Widget Manager...

if exist "C:\Users\davih\AppData\Local\Programs\Python\Python310\python.exe" (
    echo Menggunakan Python 3.10...
    "C:\Users\davih\AppData\Local\Programs\Python\Python310\python.exe" widget.py
    exit /b
)

python widget.py
if %errorlevel% neq 0 (
    echo.
    echo Gagal menggunakan perintah 'python'. Mencoba dengan 'py'...
    py widget.py
)
:end
if %errorlevel% neq 0 (
    echo.
    echo ======================================================
    echo ERROR: Python tidak ditemukan atau terjadi crash saat dijalankan.
    echo Pastikan Python dan PyQt6 sudah terinstal dengan benar.
    echo ======================================================
    pause
)
