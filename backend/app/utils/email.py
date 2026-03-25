import os
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")

async def send_otp_email(to_email: str, otp: str):

    subject = "Your OTP Code - Omni Platform"
    body = f"Your OTP is: {otp}\n\nThis OTP is valid for 5 minutes."

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = to_email

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.sendmail(EMAIL_USER, to_email, msg.as_string())
        server.quit()
        print("OTP email sent successfully")

    except Exception as e:
        print("REAL EMAIL ERROR:", e)
        raise Exception("Email sending failed")