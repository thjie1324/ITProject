# backend/database.py

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# MySQL 연결 URL, "사용자:비밀번호@호스트/데이터베이스이름" 형식
# 위에서 만든 사용자 정보와 비밀번호를 정확히 기입해주세요.
DATABASE_URL = "mysql+pymysql://monitor_user:Yjyj0907!@localhost/server_monitor"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
