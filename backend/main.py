# backend/main.py

# ==================================
# 1. Imports
# ==================================
import subprocess
import os
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import desc
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone

# Local imports
from . import models, schemas, security, mail_service
from .database import SessionLocal, engine


# ==================================
# 2. FastAPI 앱 인스턴스 및 미들웨어 설정
# ==================================
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

origins = [
    "http://localhost:5173",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================================
# 3. 데이터베이스 및 보안 관련 의존성 함수들 (문지기 등)
# ==================================
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def authenticate_user(db: Session, username: str, password: str):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not security.verify_password(password, user.hashed_password):
        return None
    return user

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except JWTError:
        raise credentials_exception
    
    user = db.query(models.User).filter(models.User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
    return user

# ==================================
# 4. 인증 관련 API 엔드포인트 (로그인/회원가입)
# ==================================
@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, username=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = security.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = security.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# ==================================
# 5. 데이터 수신 API 엔드포인트 (에이전트용)
# ==================================
@app.post("/api/metrics/cpu")
def receive_cpu_metric(metric: schemas.CPUMetricCreate, db: Session = Depends(get_db)):
    db_metric = models.CPUMetric(usage=metric.cpu_usage)
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return {"status": "success", "saved_data": db_metric}

@app.post("/api/metrics/memory")
def receive_memory_metric(metric: schemas.MemoryMetricCreate, db: Session = Depends(get_db)):
    db_metric = models.MemoryMetric(**metric.dict())
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return {"status": "success", "saved_data": db_metric}

@app.post("/api/metrics/disk")
def receive_disk_metric(metric: schemas.DiskMetricCreate, db: Session = Depends(get_db)):
    db_metric = models.DiskMetric(**metric.dict())
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return {"status": "success", "saved_data": db_metric}

@app.post("/api/logs")
# ▼▼▼ background_tasks 파라미터를 추가합니다. ▼▼▼
def receive_log_entry(log: schemas.LogEntryCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """에이전트로부터 로그 항목을 받아 위험 키워드를 검사하고, 알림이 필요한 경우 이메일을 발송합니다."""
    
    DANGER_KEYWORDS = ["FATAL", "ERROR", "CRITICAL", "FAILURE", "PANIC"]
    IGNORE_PHRASES = ["tracker-miner-fs", "xkbcomp", "JS ERROR: TypeError"]
    
    is_alert = False
    message_upper = log.message.upper()

    if any(keyword in message_upper for keyword in DANGER_KEYWORDS):
        if not any(ignore_phrase.upper() in message_upper for ignore_phrase in IGNORE_PHRASES):
            is_alert = True
    
    db_log = models.LogEntry(
        hostname=log.hostname, 
        message=log.message, 
        is_alert=is_alert
    )
    
    if is_alert:
        # ▼▼▼ 여기가 수정된 핵심! DB에서 수신자 이메일을 조회 ▼▼▼
        setting = db.query(models.Setting).filter(models.Setting.key == "alert_email").first()
        if setting and setting.value:
            recipient_email = setting.value
            background_tasks.add_task(
                mail_service.send_alert_email, 
                recipient_email, 
                log.message
            )
            
    db.add(db_log)
    db.commit()
    db.refresh(db_log)

    return {"status": "success", "saved_data": db_log}

# ==================================
# 6. 데이터 제공 API 엔드포인트 (프론트엔드용)
# ==================================

@app.get("/api/metrics/cpu/latest", response_model=schemas.CPUMetric)
def get_latest_cpu_metric(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    latest_metric = db.query(models.CPUMetric).order_by(desc(models.CPUMetric.id)).first()
    if latest_metric is None:
        raise HTTPException(status_code=404, detail="No data found")
    return latest_metric

@app.get("/api/metrics/memory/latest", response_model=schemas.MemoryMetric)
def get_latest_memory_metric(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    latest_metric = db.query(models.MemoryMetric).order_by(desc(models.MemoryMetric.id)).first()
    if latest_metric is None:
        raise HTTPException(status_code=404, detail="No data found")
    return latest_metric

@app.get("/api/metrics/disk/latest", response_model=schemas.DiskMetric)
def get_latest_disk_metric(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    latest_metric = db.query(models.DiskMetric).order_by(desc(models.DiskMetric.id)).first()
    if latest_metric is None:
        raise HTTPException(status_code=404, detail="No data found")
    return latest_metric

@app.get("/api/metrics/cpu/history", response_model=list[schemas.CPUMetric])
def get_cpu_history(
    minutes_ago: int = 10,
    db: Session = Depends(get_db), 
    current_user: schemas.User = Depends(get_current_user)
):
    start_time = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
    
    history = db.query(models.CPUMetric)\
                .filter(models.CPUMetric.timestamp >= start_time)\
                .filter((models.CPUMetric.id % 15) == 0)\
                .order_by(models.CPUMetric.timestamp.asc())\
                .all()
    return history

@app.get("/api/metrics/memory/history", response_model=list[schemas.MemoryMetric])
def get_memory_history(
    minutes_ago: int = 10,
    db: Session = Depends(get_db), 
    current_user: schemas.User = Depends(get_current_user)
):
    """지정된 시간(분) 동안의 메모리 메트릭 히스토리를 샘플링하여 반환합니다."""
    start_time = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
    
    history = db.query(models.MemoryMetric)\
                .filter(models.MemoryMetric.timestamp >= start_time)\
                .filter((models.MemoryMetric.id % 15) == 0)\
                .order_by(models.MemoryMetric.timestamp.asc())\
                .all()
    return history

@app.get("/api/logs", response_model=list[schemas.LogEntry])
def get_log_entries(
    skip: int = 0, 
    limit: int = 100, 
    keyword: str | None = None, # ▼▼▼ 검색어(keyword) 파라미터를 선택적으로 받도록 추가 ▼▼▼
    db: Session = Depends(get_db), 
    current_user: schemas.User = Depends(get_current_user)
):
    
    # 기본적으로 모든 로그를 조회하는 쿼리를 준비
    query = db.query(models.LogEntry)
    
    # ▼▼▼ 만약 keyword 파라미터가 주어졌다면, 검색 조건을 쿼리에 추가 ▼▼▼
    if keyword:
        # message 컬럼에 keyword가 포함된 로그를 필터링 (ilike는 대소문자 구분 없음)
        query = query.filter(models.LogEntry.message.ilike(f"%{keyword}%"))
    
    # 최종적으로 정렬, 페이지네이션 조건을 적용하여 쿼리 실행
    logs = query.order_by(desc(models.LogEntry.id)).offset(skip).limit(limit).all()
    return logs

@app.post("/api/command", response_model=schemas.CommandResponse)
def execute_remote_command(
    command_req: schemas.CommandRequest, 
    current_user: schemas.User = Depends(get_current_user)
):   
    # 여기에 있는 명령어만 실행 가능합니다.
    COMMAND_WHITELIST = [
        "ls -al",
        "df -h",
        "uname -a",
        "whoami",
        "pwd"
    ]

    requested_command = command_req.command.strip()

    # 화이트리스트에 없는 명령어는 거부
    if requested_command not in COMMAND_WHITELIST:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error: Command not allowed."
        )

    # 화이트리스트에 있는 안전한 명령어 실행
    try:
        # shell=True는 보안에 위험할 수 있으나, 우리는 이미 화이트리스트로 명령어를 제한했으므로 사용합니다.
        result = subprocess.run(
            requested_command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=15 
        )
        return schemas.CommandResponse(
            command=requested_command,
            return_code=result.returncode,
            output=result.stdout,
            error=result.stderr
        )
    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Command execution timed out."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )

@app.get("/api/alerts/latest", response_model=list[schemas.LogEntry])
def get_latest_alerts(limit: int = 5, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    """가장 최근에 발생한 '경고' 로그 목록을 반환합니다."""
    alerts = db.query(models.LogEntry).filter(models.LogEntry.is_alert == True).order_by(desc(models.LogEntry.id)).limit(limit).all()
    return alerts

# ==================================
# 7. 설정 관리 API (새로운 섹션)
# ==================================
# ▼▼▼ 이 두 함수를 파일의 맨 아래에 추가 ▼▼▼

BASE_DIR = Path(__file__).resolve().parent

app.mount(
    "/", 
    StaticFiles(
        # BASE_DIR(backend)의 부모(server-monitor) 폴더 밑에 있는 frontend/dist를 찾아 연결
        directory=BASE_DIR.parent / "frontend/dist", 
        html=True
    ), 
    name="static"
)

@app.get("/api/settings/alert-email", response_model=schemas.Setting)
def get_alert_email_setting(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    """알림 수신 이메일 주소 설정을 조회합니다."""
    setting = db.query(models.Setting).filter(models.Setting.key == "alert_email").first()
    if not setting:
        # 설정이 없으면 빈 값으로 기본 객체를 생성하여 반환 (프론트엔드 처리를 쉽게 하기 위함)
        return schemas.Setting(id=-1, key="alert_email", value="")
    return setting

@app.post("/api/settings/alert-email", response_model=schemas.Setting)
def update_alert_email_setting(
    setting_update: schemas.SettingUpdate,
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(get_current_user)
):
    """알림 수신 이메일 주소 설정을 저장/수정합니다."""
    db_setting = db.query(models.Setting).filter(models.Setting.key == "alert_email").first()
    if db_setting:
        # 기존 설정이 있으면 값 업데이트
        db_setting.value = setting_update.value
    else:
        # 기존 설정이 없으면 새로 생성
        db_setting = models.Setting(key="alert_email", value=setting_update.value)
        db.add(db_setting)
    
    db.commit()
    db.refresh(db_setting)
    return db_setting


