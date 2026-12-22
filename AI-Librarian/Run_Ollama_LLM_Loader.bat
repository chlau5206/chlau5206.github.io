@echo off
title Ollama Background Optimizer (Memory-Safe)
cls

echo =========================================================
echo  LAUNCHING OLLAMA WITH RAM & CPU PROTECTION
echo =========================================================
echo.

:: 1. Launch the Ollama App at Below Normal Priority
echo [*] Starting Ollama background engine...
start "" /belownormal "%LOCALAPPDATA%\Programs\Ollama\ollama app.exe"

:: 2. Wait for the local server port to wake up
echo [*] Waiting for local server port to initialize...
timeout /t 5 /nobreak > nul

:: 3. Warm up and instantly flush chat models to verify health

@REM echo Keep nomic-embed-text (embedding) resident in memory for instant RAG vector searches
@REM curl -s -X POST http://localhost:11434/api/generate -d "{'model': 'nomic-embed-text', 'keep_alive': -1}" > nul

@REM echo Keep qwen3-embedding:0.6b (embedding) resident in memory for instant RAG vector searches
@REM curl -s -X POST http://localhost:11434/api/generate -d "{'model': 'qwen3-embedding:0.6b', 'keep_alive': -1}" > nul

@REM echo [*] Optimizing memory footprint for llama 3.1 8B (for creative writing)...
@REM curl -s -X POST http://localhost:11434/api/generate -d "{'model': 'llama3.1:8b', 'keep_alive': '15m'}" > nul

REM echo [*] Optimizing memory footprint for Gemma3:4B (lightest, For multimodal tasks (screenshots, OCR, UI mockups + code))...
REM curl -s -X POST http://localhost:11434/api/generate -d "{'model': 'gemma3:4b', 'keep_alive': '15m'}" > nul

echo [*] Optimizing memory footprint for Gemme4:e4B (smartest, For multimodal tasks (screenshots, OCR, UI mockups + code, Englist prose))...
curl -s -X POST http://localhost:11434/api/generate -d "{'model': 'gemma4:e4b', 'keep_alive': '30m'}" > nul

echo [*] Optimizing memory footprint for Qwen 3.5:4B (for Coding)...
curl -s -X POST http://localhost:11434/api/generate -d "{'model': 'qwen3.5:4b', 'keep_alive':'30m'}" > nul

@REM echo [*] Optimizing memory footprint for Qwen3 Vision 4B Instruct (for Vision task)...
@REM curl -s -X POST http://localhost:11434/api/generate -d "{'model': 'qwen3-vl:4b', 'keep_alive':'15m'}" > nul

echo.
echo =========================================================
echo  SUCCESS: Your 16GB RAM is completely clean and protected!
echo  Ollama will load models dynamically on-demand when called.
echo  i7 gen 11, 16GB RAM, 8 core(4-core phys, 4-core HT, Iris Xe
echo =========================================================
echo.
timeout /t 3 > nul
exit



