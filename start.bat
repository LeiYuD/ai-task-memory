@echo off
chcp 65001 >nul
title AI 任务助手一键启动

echo ===================================================
echo 🚀 正在启动本地小模型 (Qwen 0.8B)...
echo ===================================================
:: 如果你把模型改到了别的盘或目录，请修改这里的路径
cd /d D:\python\project3\ai-task-memory\models
start "本地小模型 (llama-server)" cmd /k ""C:\Users\hangf\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-server.exe" -m Qwen3.5-0.8B-Base.Q4_K_M.gguf"

:: 稍微等一下，让小模型先加载
timeout /t 3 >nul

echo.
echo ===================================================
echo 🚀 正在启动后端服务 (FastAPI)...
echo ===================================================
cd /d %~dp0backend
start "AI任务助手后端" cmd /k "python -m uvicorn app.main:app --reload"

:: 等待2秒让后端启动
timeout /t 2 >nul

echo.
echo ===================================================
echo 🌐 正在启动前端网页...
echo ===================================================
:: 直接打开纯本地的 HTML 文件（你截图里的原理）
start "" "%~dp0frontend\index.html"

echo.
echo ✅ 启动完成！请勿关闭弹出的三个黑窗口。
pause