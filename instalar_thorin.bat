@echo off
chcp 65001 >nul
title Instalando Cerebro do Thorin

echo Criando o modelo 'thorin-dev' no Ollama...
echo.

ollama create thorin-dev -f "%~dp0Modelfile"

if %errorLevel% neq 0 (
    color 0C
    echo.
    echo [ERRO] Falha ao criar o modelo.
    echo Verifique se o Ollama esta aberto perto do relogio do Windows.
    pause
    exit /b 1
)

color 0A
echo.
echo [SUCESSO] O cerebro 'thorin-dev' foi instalado!
pause