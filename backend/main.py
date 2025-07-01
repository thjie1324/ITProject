# backend/main.py

# 1. Imports
import pandas as pd
import subprocess
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
import numpy as np
import joblib

from . import models, schemas, security, mail_service
from .database import SessionLocal, engine

# 2. 초기 설정
models.Base.metadata.create_all(bind=engine)
app = FastAPI()

# 3. AI 모델 로딩
BASE_DIR = Path(__file__).resolve().parent
try:
    cpu_anomaly_model = joblib.load(BASE_DIR / "cpu_anomaly_model.pkl")
    print("--- [AI] CPU 이상 탐지 모델 로딩 성공! ---")
except FileNotFoundError:
    cpu_anomaly_model = None
    print("--- [AI-WARN] CPU 이상 탐지 모델 파일을 찾을 수 없습니다. ---")

try:
    memory_anomaly_model = joblib.load(BASE_DIR / "memory_anomaly_model.pkl")
    print("--- [AI] 메모리 이상 탐지 모델 로딩 성공! ---")
except FileNotFoundError:
    memory_anomaly_model = None
    print("--- [AI-WARN] 메모리 이상 탐지 모델 파일을 찾을 수 없습니다. ---")

# 4. CORS 미들웨어 (개발 시에는 필요하지만, Nginx 프록시 사용 시에는 없어도 무방)
origins = ["http://localhost:5173"]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# 5. 의존성 함수들
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/token")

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

def get_current_user(request: Request, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        username: str = payload.get("sub")
        if username is None: raise credentials_exception
        token_data = schemas.TokenData(username=username)
    except JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.username == token_data.username).first()
    if user is None: raise credentials_exception
    return user

# 6. API 엔드포인트들
@app.post("/api/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, username=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password", headers={"WWW-Authenticate": "Bearer"})
    access_token = security.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/users/", response_model=schemas.User)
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

@app.post("/api/metrics/cpu")
def receive_cpu_metric(metric: schemas.CPUMetricCreate, db: Session = Depends(get_db)):
    is_anomaly_by_ai = False
    if cpu_anomaly_model:
        prediction = cpu_anomaly_model.predict(pd.DataFrame([[metric.cpu_usage]], columns=['usage']))
        if prediction[0] == -1: is_anomaly_by_ai = True
    is_anomaly_by_rule = metric.cpu_usage > 40.0
    final_is_anomaly = is_anomaly_by_ai or is_anomaly_by_rule
    if final_is_anomaly: print(f"!!! [CPU-WARN] CPU 이상 징후 감지! 사용량: {metric.cpu_usage}%")
    db_metric = models.CPUMetric(usage=metric.cpu_usage, is_anomaly=final_is_anomaly)
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return {"status": "success", "saved_data": db_metric}

@app.post("/api/metrics/memory")
def receive_memory_metric(metric: schemas.MemoryMetricCreate, db: Session = Depends(get_db)):
    is_anomaly_by_ai = False
    if memory_anomaly_model:
        prediction = memory_anomaly_model.predict(pd.DataFrame([[metric.percent]], columns=['percent']))
        if prediction[0] == -1: is_anomaly_by_ai = True
    is_anomaly_by_rule = metric.percent > 85.0
    final_is_anomaly = is_anomaly_by_ai or is_anomaly_by_rule
    if final_is_anomaly: print(f"!!! [MEMORY-WARN] 메모리 이상 징후 감지! 사용량: {metric.percent}%")
    db_metric = models.MemoryMetric(**metric.dict(), is_anomaly=final_is_anomaly)
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return {"status": "success", "saved_data": db_metric}

# (disk, log 등 다른 POST API들도 여기에 위치)
@app.post("/api/metrics/disk")
def receive_disk_metric(metric: schemas.DiskMetricCreate, db: Session = Depends(get_db)):
    db_metric = models.DiskMetric(**metric.dict())
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return {"status": "success", "saved_data": db_metric}

@app.post("/api/logs")
def receive_log_entry(log: schemas.LogEntryCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    DANGER_KEYWORDS = ["FATAL", "ERROR", "CRITICAL", "FAILURE", "PANIC"]
    IGNORE_PHRASES = ["tracker-miner-fs", "xkbcomp", "JS ERROR: TypeError"]
    is_alert = False
    message_upper = log.message.upper()
    if any(keyword in message_upper for keyword in DANGER_KEYWORDS):
        if not any(ignore_phrase.upper() in message_upper for ignore_phrase in IGNORE_PHRASES):
            is_alert = True
    if is_alert:
        setting = db.query(models.Setting).filter(models.Setting.key == "alert_email").first()
        if setting and setting.value:
            background_tasks.add_task(mail_service.send_alert_email, setting.value, log.message)
    db_log = models.LogEntry(hostname=log.hostname, message=log.message, is_alert=is_alert)
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return {"status": "success", "saved_data": db_log}

# ==================================
# 6. 데이터 제공 API 엔드포인트 (프론트엔드용) - 최종 수정본
# ==================================
@app.get("/api/metrics/cpu/latest", response_model=schemas.CPUMetric)
def get_latest_cpu_metric(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    latest_metric = db.query(models.CPUMetric).order_by(desc(models.CPUMetric.id)).first()
    if not latest_metric: raise HTTPException(status_code=404, detail="No data found")
    return latest_metric

@app.get("/api/metrics/memory/latest", response_model=schemas.MemoryMetric)
def get_latest_memory_metric(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    latest_metric = db.query(models.MemoryMetric).order_by(desc(models.MemoryMetric.id)).first()
    if not latest_metric: raise HTTPException(status_code=404, detail="No data found")
    return latest_metric

@app.get("/api/metrics/disk/latest", response_model=schemas.DiskMetric)
def get_latest_disk_metric(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    latest_metric = db.query(models.DiskMetric).order_by(desc(models.DiskMetric.id)).first()
    if not latest_metric: raise HTTPException(status_code=404, detail="No data found")
    return latest_metric
    
@app.get("/api/logs", response_model=list[schemas.LogEntry])
def get_log_entries(skip: int = 0, limit: int = 100, keyword: str | None = None, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    query = db.query(models.LogEntry)
    if keyword: query = query.filter(models.LogEntry.message.ilike(f"%{keyword}%"))
    logs = query.order_by(desc(models.LogEntry.id)).offset(skip).limit(limit).all()
    return logs

@app.get("/api/alerts/latest", response_model=list[schemas.LogEntry])
def get_latest_alerts(limit: int = 5, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    alerts = db.query(models.LogEntry).filter(models.LogEntry.is_alert == True).order_by(desc(models.LogEntry.id)).limit(limit).all()
    return alerts

@app.get("/api/settings/alert-email", response_model=schemas.Setting)
def get_alert_email_setting(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    setting = db.query(models.Setting).filter(models.Setting.key == "alert_email").first()
    if not setting: return schemas.Setting(id=-1, key="alert_email", value="")
    return setting

@app.get("/api/metrics/cpu/history", response_model=list[schemas.CPUMetric])
def get_cpu_history(minutes_ago: int = 10, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    start_time = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
    anomalies = db.query(models.CPUMetric).filter(models.CPUMetric.timestamp >= start_time, models.CPUMetric.is_anomaly == True).all()
    normal_samples = db.query(models.CPUMetric).filter(models.CPUMetric.timestamp >= start_time, models.CPUMetric.is_anomaly == False, (models.CPUMetric.id % 15) == 0).all()
    combined_history = sorted(list(set(anomalies + normal_samples)), key=lambda x: x.timestamp)
    return combined_history

@app.get("/api/metrics/memory/history", response_model=list[schemas.MemoryMetric])
def get_memory_history(minutes_ago: int = 10, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    start_time = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
    anomalies = db.query(models.MemoryMetric).filter(models.MemoryMetric.timestamp >= start_time, models.MemoryMetric.is_anomaly == True).all()
    normal_samples = db.query(models.MemoryMetric).filter(models.MemoryMetric.timestamp >= start_time, models.MemoryMetric.is_anomaly == False, (models.MemoryMetric.id % 15) == 0).all()
    combined_history = sorted(list(set(anomalies + normal_samples)), key=lambda x: x.timestamp)
    return combined_history

@app.get("/api/settings/alert-email", response_model=schemas.Setting)
def get_alert_email_setting(db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    setting = db.query(models.Setting).filter(models.Setting.key == "alert_email").first()
    if not setting: return schemas.Setting(id=-1, key="alert_email", value="")
    return setting

@app.post("/api/settings/alert-email", response_model=schemas.Setting)
def update_alert_email_setting(setting_update: schemas.SettingUpdate, db: Session = Depends(get_db), current_user: schemas.User = Depends(get_current_user)):
    db_setting = db.query(models.Setting).filter(models.Setting.key == "alert_email").first()
    if db_setting: db_setting.value = setting_update.value
    else:
        db_setting = models.Setting(key="alert_email", value=setting_update.value)
        db.add(db_setting)
    db.commit()
    db.refresh(db_setting)
    return db_setting

@app.post("/api/command", response_model=schemas.CommandResponse)
def execute_remote_command(command_req: schemas.CommandRequest, current_user: schemas.User = Depends(get_current_user)):
    COMMAND_WHITELIST = ["ls -al", "df -h", "uname -a", "whoami", "pwd"]
    requested_command = command_req.command.strip()
    if requested_command not in COMMAND_WHITELIST:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Error: Command not allowed.")
    try:
        result = subprocess.run(requested_command, shell=True, capture_output=True, text=True, timeout=15)
        return schemas.CommandResponse(command=requested_command, return_code=result.returncode, output=result.stdout, error=result.stderr)
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=status.HTTP_408_REQUEST_TIMEOUT, detail="Command execution timed out.")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"An unexpected error occurred: {str(e)}")

# 7. 정적 파일 서빙 (Catch-all)
app.mount("/assets", StaticFiles(directory=BASE_DIR.parent / "frontend/dist/assets"), name="assets")
@app.get("/{full_path:path}")
async def serve_vue_app(full_path: str):
    return FileResponse(str(BASE_DIR.parent / "frontend/dist/index.html"))

