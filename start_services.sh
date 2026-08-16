#!/usr/bin/env bash
# AI 学习伴侣一键启动（Git Bash 版）
cd "C:/Users/18149/projects/ai-learning-companion"
export JAVA_HOME="C:\Users\18149\tools\jdk17"
export PATH="$JAVA_HOME/bin:$PATH"
echo "[1/3] Python 模型服务 (:8000)"
PYTHONIOENCODING=utf-8 /e/Anaconda/python.exe model_service.py &
echo "[2/3] Java 后端 (:8080)"
java -jar backend/target/backend-0.0.1-SNAPSHOT.jar &
echo "[3/3] Vue 前端 (:5173)"
cd frontend && npm run dev &
echo "浏览器打开 http://localhost:5173"
wait
