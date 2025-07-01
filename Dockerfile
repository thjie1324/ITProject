# 1. 베이스 이미지 선택: Python 3.12의 가벼운(slim) 버전을 사용합니다.
FROM python:3.12-slim

# 2. 작업 디렉토리 설정: 컨테이너 안의 /app 폴더를 기본 작업 공간으로 지정합니다.
WORKDIR /app

# 3. 의존성 파일 복사: 먼저 requirements.txt 파일만 복사합니다.
#    (이 파일이 변경되지 않으면, Docker는 이 다음 단계의 캐시를 재사용하여 빌드 속도를 높입니다.)
COPY requirements.txt .

# 4. 의존성 설치: requirements.txt를 이용해 필요한 모든 파이썬 라이브러리를 설치합니다.
RUN python -m pip install --no-cache-dir -r requirements.txt

# 5. 나머지 소스코드 복사: 우리 백엔드 관련 코드 전체를 컨테이너 안으로 복사합니다.
#    .env 파일은 보안상 포함하지 않습니다.
COPY ./backend /app/backend
COPY ./frontend/dist /app/frontend/dist
COPY ./agent /app/agent
COPY ./send_log.py /app/send_log.py
COPY ./backend/start.sh /app/backend/start.sh

# 6. 포트 노출: 이 컨테이너가 8000번 포트를 사용함을 외부에 알립니다.
EXPOSE 8000

# 7. 서버 실행 명령어: 컨테이너가 시작될 때, uvicorn 서버를 실행합니다.
#    --host 0.0.0.0 옵션은 컨테이너 외부에서의 접속을 허용하기 위해 필수입니다.
CMD ["/app/backend/start.sh"]
