# backend/mail_service.py
import os
from dotenv import load_dotenv
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from pydantic import EmailStr

# .env 파일에서 환경 변수 로드
load_dotenv()

# fastapi-mail 설정 객체 생성
conf = ConnectionConfig(
    MAIL_USERNAME = os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD"),
    MAIL_FROM = os.getenv("MAIL_FROM"),
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587)),
    MAIL_SERVER = os.getenv("MAIL_SERVER"),
    MAIL_STARTTLS = os.getenv("MAIL_STARTTLS", 'True').lower() in ('true', '1', 't'),
    MAIL_SSL_TLS = os.getenv("MAIL_SSL_TLS", 'False').lower() in ('true', '1', 't'),
    USE_CREDENTIALS = True,
    VALIDATE_CERTS = True
)

fm = FastMail(conf)

async def send_alert_email(recipient: EmailStr, log_message: str):
    """지정된 수신자에게 위험 로그 알림 이메일을 비동기적으로 발송합니다."""
    html_content = f"""
    <html>
        <body>
            <div style="font-family: sans-serif;">
                <h2 style="color: #c0392b;">🚨 서버 위험 로그 감지</h2>
                <p>모니터링 중인 서버에서 아래와 같은 위험 등급의 로그가 감지되었습니다.</p>
                <pre style="background-color: #f4f4f4; padding: 15px; border-radius: 5px; white-space: pre-wrap; word-wrap: break-word;">{log_message}</pre>
                <p>서버 상태를 확인해주세요.</p>
                <hr>
                <p style="font-size: 0.8em; color: #7f8c8d;">- Your Monitoring System</p>
            </div>
        </body>
    </html>
    """

    message = MessageSchema(
        subject="[중요] 서버 위험 로그 알림",
        recipients=[recipient],
        body=html_content,
        subtype=MessageType.html
    )

    try:
        await fm.send_message(message)
        print(f"알림 이메일 발송 성공: {recipient}")
    except Exception as e:
        print(f"알림 이메일 발송 실패: {e}")
