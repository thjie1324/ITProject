from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, Histogram, generate_latest
from starlette.responses import Response

import time
import logging
import asyncio
import pyodbc # db 연결 라이브러리

# pip install FastAPI, Uvicorn, promethus_client, asyncio, pyodbc

# 로그 파일 생성 및 로깅 설정
app = FastAPI() # fastapi 객체 생성
logging.basicConfig(filename="accessing.log", level=logging.INFO, format="%(asctime)s - %(message)s")
# 로그 형식은 날짜 - 메시지

# 프로메테우스 메트릭 정의 (/metrics 엔드포인트 활용하여 프로메테우스가 직접 수집)
request_count = Counter("app_request_total", "total number of requet") # 요청 수 카운터
request_Latency = Histogram("app_requet_latency", "request latency in seconds") # 응답 시간 기록

conn_s = (
    "driver={ODBC Driver 17 for SQL Server};" # ms-sql ODBC 드라이버를 활용한 연결
    "Server=LAPTOP-C87JHFK7\SQLEXPRESS;" # ssms의 개체탐색기 서버 이름 개별 입력 필요
    "Database=Summer_PJ;" 
    "UID=sa;" #id와 
    "PWD=kit2025!;" # pw가 바뀌었다면 개별 입력 필요. 같은 경우 수정 불필요.
    )

# API 엔드포인트
@app.get("/api/fast")
async def fast_response():
    return {"message" : "빠른 응답"}

@app.get("/api/slow")
async def slow_response():
    #time.sleep(3)
    await asyncio.sleep(3)
    return {"message" : "지연 응답"}

@app.get("/api/error")
async def error_response():
    raise Exception("internal server error")

@app.get("/api/load") # 자원 부하 테스트
async def load_response():
    result = 0
    for i in range(1000000): #1백만까지 합산
        result += i
    return {"message" : "CPU Load test", "result":result}

@app.get("/api/log")
async def log_response(request: Request):
    ip = request.client.host
    user_agent = request.headers.get("user-agent", "unknown")
    logging.info(f"Log test IP : {ip}, user_agent : {user_agent}")
    return {"message" : "Log Access"}

# 프로메테우스가 직접 수집하도록 엔드포인트 노출 (초당 처리량, 응답시간 등 수집)
@app.get("/api/metrics")
def metrics():
    return Response(generate_latest(), media_type = "text/plain")

@app.get("/api/database")
def db_set():
    conn = pyodbc.connect(conn_s) # conn에 입력된 문자열대로 db 연결 시도
    cursor = conn.cursor() # sql문 실행을 위해선 cursor 객체가 필요하여 생성.
    cursor.execute("select * from b_board") # cursor 객체를 활용해 해당 sql 쿼리를 execute(실행) 함
    rows = cursor.fetchall() # 검색된 모든 행을 가져와 리스트로 저장.
    columns = [column[0] for column in cursor.description] # 검색된 자료들의 필드명을 모두 추출. (컬럼 변수 0번지에 해당 필드명들이 있을 것이므로)
    cursor.close() # db 자원 해제
    conn.close() # db 연결 종료

    db_result = [dict(zip(columns, row)) for row in rows] #columns에는 필드명이, row에는 각 필드의 값들이 있음. 이를 매핑.
    return {"data": db_result} # dictionary 형태로 결과 리턴


@app.middleware("http") # 미들웨어
async def log_all_requests(request: Request, call_next):
    request_count.inc()
 
    start = time.time()
    duration = time.time() - start
    response = await call_next(request)
    request_Latency.observe(duration)

    ip = request.client.host
    user_agent = request.headers.get("user-agent", "unknown")
    path = request.url.path
    method = request.method
    status = response.status_code
    duration_ms = round((time.time() - start) * 1000, 2)

    logging.info(f"{method} {path} from IP : {ip}, User_Agent : {user_agent}, Status : {status}, Duration : {duration}ms")

    return response


# uvicorn App_API_Check:app --reload --host 0.0.0.0 --port 8000