#!/bin/bash

# Uvicorn 서버를 포그라운드에서 실행하기 전에,
# 에이전트를 백그라운드에서 먼저 실행합니다 (& 기호가 백그라운드 실행을 의미).
echo "Starting Agent in background..."
python -m agent.agent &

# 포그라운드에서 Uvicorn 서버 실행
# 이 프로세스가 컨테이너의 메인 프로세스가 되어, 컨테이너가 꺼지지 않게 합니다.
echo "Starting Uvicorn server in foreground..."
uvicorn backend.main:app --host 0.0.0.0 --port 8000