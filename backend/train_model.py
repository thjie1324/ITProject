# backend/train_model.py

import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib
from pathlib import Path
from sqlalchemy.orm import Session
from .database import SessionLocal
from . import models
from datetime import datetime, timedelta, timezone

# --- 설정값 ---
TRAINING_DATA_HOURS = 24  # 모델 훈련에 사용할 과거 데이터 시간 (24시간)
BASE_DIR = Path(__file__).resolve().parent
CPU_MODEL_PATH = BASE_DIR / "cpu_anomaly_model.pkl"
MEMORY_MODEL_PATH = BASE_DIR / "memory_anomaly_model.pkl"

def train_and_save_cpu_model():
    """DB에서 데이터를 가져와 모델을 훈련하고 파일로 저장합니다."""
    
    print(">>> [1/4] 모델 훈련을 시작합니다.")
    db: Session = SessionLocal()
    
    try:
        # 1. DB에서 훈련 데이터 가져오기
        print(f">>> [2/4] 지난 {TRAINING_DATA_HOURS}시간 동안의 CPU 데이터를 DB에서 가져옵니다...")
        start_time = datetime.now(timezone.utc) - timedelta(hours=TRAINING_DATA_HOURS)
        
        query_result = db.query(models.CPUMetric.usage)\
                         .filter(models.CPUMetric.timestamp >= start_time)\
                         .all()

        # 데이터가 너무 적으면 훈련의 의미가 없으므로 중단
        if len(query_result) < 100:
            print(f"!!! 경고: 훈련 데이터가 {len(query_result)}개로 너무 적습니다. 모델을 훈련하지 않습니다.")
            return

        # Pandas DataFrame으로 변환
        df = pd.DataFrame(query_result, columns=['usage'])
        print(f">>> DB에서 총 {len(df)}개의 데이터 포인트를 가져왔습니다.")

        # 2. Isolation Forest 모델 훈련시키기
        print(">>> [3/4] Isolation Forest 모델을 훈련합니다...")
        # contamination: 데이터 중 이상치의 비율을 어느정도로 추정할지. 'auto'는 자동으로 설정.
        model = IsolationForest(n_estimators=100, contamination=0.01, random_state=42)
        model.fit(df[['usage']]) # 'usage' 컬럼을 가지고 훈련
        print(">>> 모델 훈련 완료.")

        # 3. 훈련된 모델을 파일로 저장하기
        print(f">>> [4/4] 훈련된 모델을 '{CPU_MODEL_PATH}' 파일로 저장합니다...")
        joblib.dump(model, CPU_MODEL_PATH)
        print(f"--- 성공! CPU 모델이 '{CPU_MODEL_PATH}'에 저장되었습니다. ---")

    finally:
        db.close()

def train_and_save_memory_model():
    """DB에서 데이터를 가져와 모델을 훈련하고 파일로 저장합니다."""
    
    print(">>> [1/4] 모델 훈련을 시작합니다.")
    db: Session = SessionLocal()
    
    try:
        # 1. DB에서 훈련 데이터 가져오기
        print(f">>> [2/4] 지난 {TRAINING_DATA_HOURS}시간 동안의 메모리 데이터를 DB에서 가져옵니다...")
        start_time = datetime.now(timezone.utc) - timedelta(hours=TRAINING_DATA_HOURS)
        
        query_result = db.query(models.MemoryMetric.percent)\
                         .filter(models.MemoryMetric.timestamp >= start_time)\
                         .all()

        if len(query_result) < 100:
            print(f"!!! 경고: 메모리 훈련 데이터가 {len(query_result)}개로 너무 적습니다. 모델을 훈련하지 않습니다.")
            return

        df = pd.DataFrame(query_result, columns=['percent'])
        print(f">>> DB에서 총 {len(df)}개의 메모리 데이터 포인트를 가져왔습니다.")

        # 2. Isolation Forest 모델 훈련시키기
        print(">>> [3/4] Isolation Forest 모델을 훈련합니다...")
        # 메모리는 보통 CPU보다 변동이 적으므로, 민감도를 조금 더 낮게 설정 (0.5%)
        model = IsolationForest(n_estimators=100, contamination=0.005, random_state=42)
        model.fit(df[['percent']])
        print(">>> 모델 훈련 완료.")

        # 3. 훈련된 모델을 파일로 저장하기
        print(f">>> [4/4] 훈련된 모델을 '{MEMORY_MODEL_PATH}' 파일로 저장합니다...")
        joblib.dump(model, MEMORY_MODEL_PATH)
        print(f"--- 성공! 메모리 모델이 '{MEMORY_MODEL_PATH}'에 저장되었습니다. ---")

    finally:
        db.close()

# 이 스크립트가 직접 실행될 때만 train_and_save_model 함수를 호출
if __name__ == "__main__":
    train_and_save_cpu_model()
    train_and_save_memory_model()