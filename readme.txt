## 1. 이전과의 주요 변경점 (아키텍처 변화)
해당 프로젝트는 '외부 접속' 문제를 해결하기 위해, 실행 방식을 더 안정적이고 실제 서비스와 유사한 구조로 변경

## 기존 방식: 백엔드 서버(uvicorn)와 프론트엔드 개발 서버(npm run dev)를 각각 별도로 실행 이 방식은 프론트엔드 코드를 수정할 때 편리하지만, 외부 접속 시 복잡한 네트워크 및 보안 문제를 유발함

## 새로운 방식 (현재):

프론트엔드 프로젝트를 하나의 완성된 '웹사이트 묶음(정적 파일)'으로 **빌드(npm run build)**
**FastAPI 백엔드 서버가 API 기능과 함께, 이 빌드된 웹사이트(UI)까지 직접 제공(Serving)**
이제 프로젝트는 단 하나의 서버 프로세스(uvicorn on port 8000)만으로 동작하는, 훨씬 더 단순하고 안정적인 구조를 가짐

## 2. 새로운 프로젝트 실행 및 테스트 순서
이제 프로젝트를 실행하고 외부에서 테스트하는 순서는 아래 순서를 따름

## A. 최초 설정 (팀원이 처음 프로젝트를 받았을 때)
Git에서 코드 내려받기: 
git clone https://github.com/thjie1324/ITProject.git
cd ITProject

## 백엔드 환경 설정:
# 가상 환경 생성
python3 -m venv venv
# 가상 환경 활성화
source venv/bin/activate
# 백엔드 필수 라이브러리 설치
pip install -r requirements.txt

## 프론트엔드 환경 설정 및 빌드:
# frontend 폴더로 이동
cd frontend
# 프론트엔드 필수 라이브러리 설치
npm install
# UI 최종 결과물 생성 (dist 폴더 생성)
npm run build
# 다시 프로젝트 최상위 폴더로 이동
cd ..

## .env 파일 생성: 최상위 폴더에 .env 파일을 만들고, 이메일 서버 정보를 입력

## B. 일상적인 실행 (개발을 시작할 때)
이제 프로젝트를 실행할 때 필요한 터미널은 단 2개임 (npm run dev는 더 이상 사용 x)

[터미널 1] 백엔드 서버 실행: (API와 웹 UI를 모두 제공)

server-monitor 폴더로 이동
source venv/bin/activate 로 가상 환경 활성화
uvicorn backend.main:app --reload 실행
[터미널 2] 에이전트 실행:

server-monitor 폴더로 이동
source venv/bin/activate 로 가상 환경 활성화
python agent/agent.py 실행

## C. 외부 접속 테스트
[터미널 3] (새 터미널)에서 ngrok을 실행하여, 백엔드 서버의 8000번 포트를 외부에 노출 :
# ngrok 파일이 있는 위치에서 실행
./ngrok http 8000

ngrok이 생성해준 https://...ngrok-free.app 주소를 팀원에게 전달
팀원은 이 주소로 접속하여 로그인 화면이 나타나는지 확인 (최초 접속 시 'Visit Site' 버튼 클릭 필요)

## 3. 향후 프론트엔드 UI를 수정하고 싶을 때
'빌드'된 결과물은 이미 '완제품'이므로, UI를 수정하려면 아래와 같은 과정을 거쳐야 함

개발: 평소처럼 **[터미널 2]**에서 frontend 폴더로 이동 후 npm run dev를 실행한 뒤. 웹 브라우저에서 http://localhost:5173 주소로 접속하여 실시간으로 UI 변경사항을 확인하며 개발
반영: UI 개발이 완료되면, npm run dev를 Ctrl+C로 끄고, npm run build 명령어를 다시 실행
확인: 이 명령은 frontend/dist 폴더의 내용을 최신 버전으로 덮어씀. 이제 다시 백엔드 서버(uvicorn)를 통해 접속하면 변경된 UI가 보이게 됨
