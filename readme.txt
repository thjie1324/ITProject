## 서버 모니터링 및 관리 프로그램

## 1. 프로젝트 개요
리눅스 서버 환경의 상태를 실시간으로 모니터링하고, 로그를 분석하며, 원격으로 제어할 수 있는 웹 기반 관리 프로그램

## 2. 주요 기술 스택
- **Backend:** Python, FastAPI, SQLAlchemy
- **Frontend:** Vue.js, Vite, Chart.js
- **Database:** MySQL
- **Dev Environment:** Ubuntu, venv, nvm

## 3. 개발 환경 설정
### Backend (Python)
```bash
# 1. 가상 환경 생성 및 활성화
python3 -m venv venv
source venv/bin/activate

# 2. 필요한 라이브러리 설치
pip install -r requirements.txt
```

### Frontend (Node.js)
```bash
# 1. frontend 폴더로 이동
cd frontend

# 2. 필요한 라이브러리 설치
npm install
```

## 4. 실행 방법
프로젝트를 실행하려면 총 3개의 터미널이 필요

1.  **터미널 1 (Backend):** `server-monitor` 폴더에서 `uvicorn backend.main:app --reload` 실행
2.  **터미널 2 (Frontend):** `server-monitor/frontend` 폴더에서 `npm run dev` 실행
3.  **터미널 3 (Agent):** `server-monitor` 폴더에서 `python agent/agent.py` 실행
