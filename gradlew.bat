@echo off
setlocal
python "%~dp0tools\omega_toolchain.py" exec-gradle %*
