# agent/agent.py

import psutil
import time
import requests
import threading # ▼▼▼ 멀티스레딩을 위한 라이브러리 ▼▼▼
import socket    # ▼▼▼ 호스트 이름을 가져오기 위한 라이브러리 ▼▼▼

# --- API 엔드포인트 주소들 ---
API_BASE_URL = "http://127.0.0.1:8000"
CPU_API_URL = f"{API_BASE_URL}/api/metrics/cpu"
MEMORY_API_URL = f"{API_BASE_URL}/api/metrics/memory"
DISK_API_URL = f"{API_BASE_URL}/api/metrics/disk"
LOG_API_URL = f"{API_BASE_URL}/api/logs" # ▼▼▼ 로그 API 주소 추가 ▼▼▼

# --- 데이터 수집 함수들 ---
def get_cpu_usage():
    return psutil.cpu_percent(interval=1)

def get_memory_info():
    mem = psutil.virtual_memory()
    return {"total": mem.total, "available": mem.available, "percent": mem.percent, "used": mem.used}

def get_disk_info():
    disk = psutil.disk_usage('/')
    return {"mountpoint": '/', "total": disk.total, "used": disk.used, "free": disk.free, "percent": disk.percent}

# --- 작업 스레드 1: 메트릭 수집 및 전송 ---
def collect_and_send_metrics():
    """1초마다 CPU, 메모리, 디스크 정보를 수집하여 서버로 전송합니다."""
    while True:
        try:
            # CPU
            cpu_usage = get_cpu_usage() # get_cpu_usage에 interval=1이 있어 이 함수가 1초를 소모함
            print(f"CPU: {cpu_usage}%")
            requests.post(CPU_API_URL, json={"cpu_usage": cpu_usage})
            
            # Memory
            mem_info = get_memory_info()
            print(f"Memory: {mem_info['percent']}%")
            requests.post(MEMORY_API_URL, json=mem_info)

            # Disk
            disk_info = get_disk_info()
            print(f"Disk: {disk_info['percent']}%")
            requests.post(DISK_API_URL, json=disk_info)

            print("-" * 20)
        except requests.exceptions.RequestException as e:
            print(f" > 데이터 전송 실패: {e}")
        except Exception as e:
            print(f" > 메트릭 수집 중 오류 발생: {e}")

# --- 작업 스레드 2: 로그 파일 감시 및 전송 ---
def watch_log_file():
    """/var/log/syslog 파일을 실시간으로 감시하며 새 로그를 서버로 전송합니다."""
    hostname = socket.gethostname() # 현재 장비의 호스트 이름을 가져옴
    log_file_path = '/var/log/syslog'
    
    try:
        with open(log_file_path, 'r') as f:
            # 파일의 맨 끝으로 이동
            f.seek(0, 2)
            print(f"'{log_file_path}' 파일 감시 시작...")
            
            while True:
                line = f.readline()
                if not line:
                    # 새로운 라인이 없으면 잠시 대기
                    time.sleep(0.1)
                    continue
                
                # 새로운 로그 발견!
                log_message = line.strip()
                print(f"새로운 로그 발견: {log_message}")
                try:
                    requests.post(LOG_API_URL, json={"hostname": hostname, "message": log_message})
                except requests.exceptions.RequestException as e:
                    print(f" > 로그 전송 실패: {e}")

    except FileNotFoundError:
        print(f"오류: 로그 파일을 찾을 수 없습니다 - {log_file_path}")
    except Exception as e:
        print(f" > 로그 감시 중 오류 발생: {e}")

# --- 메인 프로그램 실행 ---
if __name__ == "__main__":
    print("통합 모니터링 에이전트를 시작합니다. (중지하려면 Ctrl+C)")

    # 1번 일꾼(스레드) 생성: 메트릭 수집
    metrics_thread = threading.Thread(target=collect_and_send_metrics)
    metrics_thread.daemon = True # 메인 프로그램이 종료되면 이 스레드도 함께 종료됨
    
    # 2번 일꾼(스레드) 생성: 로그 감시
    log_thread = threading.Thread(target=watch_log_file)
    log_thread.daemon = True

    # 두 일꾼 모두 일 시작!
    metrics_thread.start()
    log_thread.start()

    # 메인 프로그램은 두 스레드가 일하는 동안 키보드 입력(Ctrl+C)을 기다림
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("에이전트를 종료합니다.")