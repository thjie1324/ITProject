# send_log.py

import syslog
import sys

# 스크립트 실행 시 로그 메시지를 인자로 받았는지 확인
if len(sys.argv) < 2:
    print("오류: 로그 메시지를 함께 입력해주세요.")
    print("사용법: python send_log.py \"여기에 로그 메시지 입력\"")
    sys.exit(1)

# 커맨드라인에서 두 번째 인자(로그 메시지)를 가져옴
log_message = sys.argv[1]

# 로컬 시스템의 syslog 데몬에게 로그 메시지를 보냄
# syslog.LOG_INFO는 로그의 심각도 수준을 의미 (일반 정보)
syslog.syslog(syslog.LOG_INFO, log_message)

# 사용자에게 성공적으로 보냈음을 알려줌
print(f"Log sent to system: '{log_message}'")