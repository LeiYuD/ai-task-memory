@echo off
chcp 65001 >nul
title AI 任务助手一键启动

echo ===================================================
echo 🚀 [1/4] 尝试启动本地小模型 (如果路径不对请忽略此步)...
echo ===================================================
if exist "C:\Users\hangf\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-server.exe" (
    cd /d D:\python\project3\ai-task-memory\models
    start "本地小模型 (llama-server)" cmd /k ""C:\Users\hangf\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-server.exe" -m Qwen3.5-0.8B-Base.Q4_K_M.gguf --port 9931"
) else (
    echo ⚠️ 未找到本地模型，系统将自动降级为纯云端大模型模式。
)

timeout /t 3 >nul

echo.
echo ===================================================
echo 🚀 [2/4] 正在启动后端服务 (FastAPI)...
echo ===================================================
cd /d %~dp0backend
start "AI任务助手后端" cmd /k "python -m uvicorn app.main:app --reload"

timeout /t 2 >nul

echo.
echo ===================================================
echo 🌐 [3/4] 正在启动前端网页...
echo ===================================================
start "" "%~dp0frontend\index.html"

echo.
echo ===================================================
echo 🤖 [4/4] 正在启动 QQ 机器人...
echo ===================================================
start "QQ 机器人服务" cmd /k "python qq_bot.py"

echo.
echo ✅ 启动完成！请勿关闭弹出的窗口。
pause