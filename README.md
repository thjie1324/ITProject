## 주요 파일 및 폴더 설명

이 프로젝트는 `agent`, `backend`, `frontend` 세 가지 주요 파트로 구성되어 있습니다.

### Root

-   `agent/agent.py`: 모니터링 대상 서버에서 실행되며, CPU, 메모리, 디스크, 로그 등 시스템 정보를 주기적으로 수집하여 백엔드로 전송하는 역할을 합니다. 멀티스레딩으로 메트릭 수집과 로그 감시를 동시에 수행합니다.
-   `send_log.py`: 시스템 로그를 인위적으로 발생시켜 로그 감시 및 알림 기능을 테스트하기 위한 유틸리티 스크립트입니다.
-   `requirements.txt`: 백엔드 서버와 에이전트를 실행하는 데 필요한 모든 파이썬 라이브러리와 그 버전이 명시된 파일입니다.
-   `.env`: 이메일 서버 접속 정보 등 민감한 환경 변수를 저장하는 파일입니다. **(주의: 이 파일은 .gitignore에 포함되어 GitHub에 올라가지 않습니다.)**

###  Backend

-   `main.py`: FastAPI 애플리케이션의 메인 파일입니다. 모든 API 엔드포인트(경로)와 핵심 로직이 정의되어 있습니다.
-   `models.py`: 데이터베이스 테이블의 구조를 SQLAlchemy ORM 모델 클래스로 정의합니다.
-   `schemas.py`: API가 요청/응답에 사용하는 데이터의 형태(schema)를 Pydantic 모델로 정의하여 데이터 유효성을 검증합니다.
-   `security.py`: 사용자 비밀번호 해싱, JWT 생성 및 검증 등 보안과 관련된 모든 기능을 담당합니다.
-   `mail_service.py`: 이메일 발송 서버에 접속하고, 알림 이메일을 보내는 로직을 담당합니다.

### Frontend

-   `frontend/src/main.js`: Vue 애플리케이션의 시작점(entrypoint)입니다. Vue 앱을 생성하고, 라우터 등의 플러그인을 등록합니다.
-   `frontend/src/App.vue`: 모든 페이지를 감싸는 최상위 셸(shell) 컴포넌트입니다. 공통 네비게이션 메뉴, 로그아웃 버튼, 알림창 등이 여기에 위치합니다.
-   `frontend/src/router/index.js`: 페이지 간의 이동 경로를 정의하고, 로그인한 사용자만 특정 페이지에 접근할 수 있도록 하는 '네비게이션 가드'를 설정합니다.
-   `frontend/src/views/`: 각 페이지에 해당하는 메인 컴포넌트들(`DashboardView.vue`, `LogView.vue` 등)이 위치합니다.
-   `frontend/src/components/`: 여러 페이지에서 재사용되는 작은 UI 조각들(예: `UsageDoughnutChart.vue`)이 위치합니다.
-   `frontend/src/store.js`: 사용자의 로그인 상태(토큰)를 앱 전체에서 공유하고 관리하기 위한 간단한 상태 저장소입니다.
-   `frontend/src/api.js`: 백엔드 API와 통신하기 위한 `axios` 클라이언트입니다. 모든 요청에 자동으로 인증 토큰을 추가하는 '인터셉터' 기능이 포함되어 있습니다.
