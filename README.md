# 지능형 서버 관리 및 모니터링 플랫폼

**단순 모니터링을 넘어, 로그와 메트릭의 이상 징후를 스스로 감지하고 통보하는 지능형 서버 관제 솔루션**

<br>

## 주요 기능

* **실시간 통합 대시보드:** CPU, 메모리, 디스크 사용률 및 변화 추이 실시간 시각화
* **지능형 분석 및 알림:** AI와 규칙 기반의 이상 징후 탐지 및 실시간 UI/이메일 알림
* **원격 관리 및 제어:** 로그 검색/필터링 및 보안이 확보된 원격 명령어 실행
* **사용자 인증:** JWT 기반의 안전한 로그인 및 API 접근 제어

<br>

## 주요 기술 스택 

* **Backend:** `Python`, `FastAPI`, `SQLAlchemy`
* **Frontend:** `Vue.js 3`, `Vite`, `ECharts`
* **Database:** `MySQL`
* **AI & Data:** `scikit-learn`, `pandas`, 'IsolationForest'
* **DevOps & Tools:** `Docker`, `Docker Compose`, `Git`, `GitHub`, `Nginx`

<br>

## 프로젝트 상세 구조

이 프로젝트는 `agent`, `backend`, `frontend` 세 가지 주요 파트로 구성되어 있습니다.

### **Root**

-   `agent/agent.py`: 모니터링 대상 서버에서 실행되며, CPU, 메모리, 디스크, 로그 등 시스템 정보를 주기적으로 수집하여 백엔드로 전송하는 역할을 합니다. 멀티스레딩으로 메트릭 수집과 로그 감시를 동시에 수행합니다.
-   `send_log.py`: 시스템 로그를 인위적으로 발생시켜 로그 감시 및 알림 기능을 테스트하기 위한 유틸리티 스크립트입니다.
-   `requirements.txt`: 백엔드 서버와 에이전트를 실행하는 데 필요한 모든 파이썬 라이브러리와 그 버전이 명시된 파일입니다.
-   `.env`: 이메일 서버 접속 정보 등 민감한 환경 변수를 저장하는 파일입니다. **(주의: 이 파일은 .gitignore에 포함되어 GitHub에 올라가지 않습니다.)**
-   `Dockerfile`: 백엔드 서비스의 Docker 이미지를 만들기 위한 설계도입니다.
-   `Dockerfile.frontend`: 프론트엔드 서비스의 Docker 이미지를 만들기 위한 설계도입니다.
-   `docker-compose.yml`: 모든 서비스(DB, 백엔드, 프론트엔드)를 조립하고 함께 실행하기 위한 총괄 설계도입니다.
-   `nginx.conf`: 프론트엔드 컨테이너 내부에서 동작하는 Nginx 웹서버의 설정 파일입니다.

### **Backend**

-   `main.py`: FastAPI 애플리케이션의 메인 파일입니다. 모든 API 엔드포인트(경로)와 핵심 로직이 정의되어 있습니다.
-   `models.py`: 데이터베이스 테이블의 구조를 SQLAlchemy ORM 모델 클래스로 정의합니다.
-   `schemas.py`: API가 요청/응답에 사용하는 데이터의 형태(schema)를 Pydantic 모델로 정의하여 데이터 유효성을 검증합니다.
-   `security.py`: 사용자 비밀번호 해싱, JWT 생성 및 검증 등 보안과 관련된 모든 기능을 담당합니다.
-   `mail_service.py`: 이메일 발송 서버에 접속하고, 알림 이메일을 보내는 로직을 담당합니다.
-   `train_model.py`: DB에 쌓인 데이터를 바탕으로 AI 이상 탐지 모델을 훈련시키고, 훈련된 모델을 파일로 저장하는 스크립트입니다.

### **Frontend**

-   `frontend/src/main.js`: Vue 애플리케이션의 시작점(entrypoint)입니다. Vue 앱을 생성하고, 라우터 등의 플러그인을 등록합니다.
-   `frontend/src/App.vue`: 모든 페이지를 감싸는 최상위 셸(shell) 컴포넌트입니다. 공통 사이드바 네비게이션, 알림창 등이 여기에 위치합니다.
-   `frontend/src/router/index.js`: 페이지 간의 이동 경로를 정의하고, 로그인한 사용자만 특정 페이지에 접근할 수 있도록 하는 '네비게이션 가드'를 설정합니다.
-   `frontend/src/views/`: 각 페이지에 해당하는 메인 컴포넌트들(`DashboardView.vue`, `LogView.vue` 등)이 위치합니다.
-   `frontend/src/components/`: 여러 페이지에서 재사용되는 작은 UI 조각들(예: `MetricEChart.vue`)이 위치합니다.
-   `frontend/src/store.js`: 사용자의 로그인 상태(토큰)를 앱 전체에서 공유하고 관리하기 위한 간단한 상태 저장소입니다.
-   `frontend/src/api.js`: 백엔드 API와 통신하기 위한 `axios` 클라이언트입니다. 모든 요청에 자동으로 인증 토큰을 추가하는 '인터셉터' 기능이 포함되어 있습니다.

<br>

## 프로젝트 시작

### **필수 준비물**

* **Git**
* **Docker Desktop** (Windows/Mac) 또는 **Docker Engine** (Linux)

### **최초 설정**

1.  **Git에서 프로젝트 내려받기:**
    ```bash
    git clone [https://github.com/thjie1324/ITProject.git](https://github.com/thjie1324/ITProject.git)
    cd ITProject
    ```

2.  **환경 변수 파일 생성:**
    `.env.example` 파일을 복사하여 `.env` 파일을 생성하고, 내용을 자신의 정보에 맞게 수정합니다(주석이 첨부되어 있음).
    ```bash
    cp .env.example .env
    ```

3.  **프론트엔드 빌드(기본적으로 최초 1회 실행하며, 이후로는 파일 자체에 수정사항이 생겼을때만 빌드):**
    ```bash
    cd frontend
    npm install
    npm run build
    cd ..
    ```

### **실행**

프로젝트 최상위 폴더에서 아래 명령어 하나만 실행합니다.
```bash
docker compose up --build (또는 바탕화면에서 ser-up 단축 명령어(먹힐경우))
```
모든 서비스가 켜지면, 웹 브라우저에서 **`http://localhost:8080`** 으로 접속합니다.

### **로그인(매우 중요)***

### 최초 사용자 등록 및 로그인

`docker compose up`으로 시스템을 처음 실행하면, 데이터베이스가 비어있어 로그인할 수 있는 계정이 없으므로 아래 절차에 따라 첫 번째 관리자 계정을 생성해야 합니다.

1.  시스템이 모두 실행된 것을 확인한 뒤, **새로운 터미널**을 엽니다.
2.  아래 `curl` 명령어를 실행하여, 원하는 아이디와 비밀번호로 첫 사용자를 등록합니다. (예시: `admin` / `admin_password_123!`)

    ```bash
    curl -X POST "http://localhost:8080/api/users/" \
    -H "Content-Type: application/json" \
    -d '{"username": "admin", "password": "admin_password_123!"}'
    ```
    *(`username`과 `password`를 원하는 값으로 변경하여 사용하세요.)*

3.  터미널에 `{"id":1,"username":"admin"}` 과 같은 성공 응답이 오면, 이제 웹 브라우저(`http://localhost:8080`)로 돌아가 방금 만든 아이디와 비밀번호로 로그인합니다.

이제부터 모든 기능을 정상적으로 사용할 수 있습니다.

### **기타 사항**

## 개발 편의성 팁: 단축 명령어(Alias) 사용하기

매번 긴 명령어를 입력하는 것이 번거롭다면, 셸의 `alias` 기능을 사용하여 이 프로젝트 전용 단축키를 만들 수 있습니다.

1.  터미널에서 `nano ~/.bashrc` 명령어로 설정 파일을 엽니다.
2.  파일 맨 아래에 아래 내용을 붙여넣습니다.

    ```bash
    # ITProject 별칭
    # 아래 경로를 자신의 프로젝트 폴더 위치에 맞게 수정해주세요.
    export ITPROJECT_DIR="$HOME/바탕화면/ITProject"

    alias ser-up='cd $ITPROJECT_DIR && docker compose up --build'
    alias ser-down='cd $ITPROJECT_DIR && docker compose down'
    alias ser-logs='cd $ITPROJECT_DIR && docker compose logs -f'
    ```
3.  파일을 저장하고 닫은 뒤, 터미널에 `source ~/.bashrc`를 실행하면 바로 적용됩니다(안될경우 터미널 자체를 종료후 재실행). 이제 `ser-up` 명령어만으로 전체 시스템을 실행할 수 있습니다.
