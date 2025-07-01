# backend/models.py

from sqlalchemy import Column, Integer, BigInteger, String, Float, DateTime, BigInteger, Text, Boolean
from sqlalchemy.sql import func
from .database import Base

class CPUMetric(Base):
    __tablename__ = "cpu_metrics"

    id = Column(Integer, primary_key=True, index=True)
    usage = Column(Float, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    is_anomaly = Column(Boolean, default=False, nullable=False)
class MemoryMetric(Base):
    __tablename__ = "memory_metrics"

    id = Column(Integer, primary_key=True, index=True)
    total = Column(BigInteger, nullable=False)  # 전체 메모리 (byte)
    available = Column(BigInteger, nullable=False) # 사용 가능 메모리 (byte)
    percent = Column(Float, nullable=False)     # 사용률 (%)
    used = Column(BigInteger, nullable=False)      # 사용 중인 메모리 (byte)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    is_anomaly = Column(Boolean, default=False, nullable=False)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

class DiskMetric(Base):
    __tablename__ = "disk_metrics"

    id = Column(Integer, primary_key=True, index=True)
    mountpoint = Column(String(255), nullable=False) # 마운트 경로 (e.g., "/")
    total = Column(BigInteger, nullable=False)
    used = Column(BigInteger, nullable=False)
    free = Column(BigInteger, nullable=False)
    percent = Column(Float, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

class LogEntry(Base):
    __tablename__ = "log_entries"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    hostname = Column(String(255)) # 로그가 발생한 서버 호스트 이름
    message = Column(Text) # 로그 메시지 본문 (길 수 있으므로 Text 타입 사용)
    is_alert = Column(Boolean, default=False, nullable=False)

class Setting(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True)
    key = Column(String(50), unique=True, index=True, nullable=False)
    value = Column(String(255), nullable=True)