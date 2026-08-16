@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set ROOT=C:\Users\18149\projects\ai-learning-companion
cd /d %ROOT%

echo ==========================================
echo  AI 学习伴侣 - 一键启动
echo ==========================================

echo [1/3] 启动 Python 模型服务 (:8000)...
start "Python模型服务" cmd /k "set PYTHONIOENCODING=utf-8 && cd /d %ROOT% && E:\Anaconda\python.exe model_service.py"

echo [2/3] 启动 Java 后端 (:8080)...
start "Java后端" cmd /k "cd /d %ROOT%\backend && C:\Users\18149\tools\jdk17\bin\java.exe -jar target\backend-0.0.1-SNAPSHOT.jar"

echo [3/3] 启动 Vue 前端 (:5173)...
start "Vue前端" cmd /k "cd /d %ROOT%\frontend && npm run dev"

echo.
echo 全部启动中，浏览器打开 http://localhost:5173 查看
echo 三个黑色窗口请保持打开，关掉 = 停服务
pause
