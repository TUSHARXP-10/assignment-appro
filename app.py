# app.py
import os
import smtplib
import mimetypes
from email.message import EmailMessage
from flask import Flask, jsonify
from dotenv import load_dotenv
from selenium_fill import fill_form_and_capture, setup_driver

load_dotenv()  # reads .env

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")  # app password recommended
TO_ADDR = "tech@themedius.ai"
CC_ADDR = "hr@themedius.ai"
SUBJECT = "Python (Selenium) Assignment - Tushar R Chandane"

RESUME_PATH = "resume.pdf"

app = Flask(__name__)

def send_email_with_attachments(smtp_user, smtp_pass, to_addr, cc_addr, subject, body, attachments):
    msg = EmailMessage()
    msg["From"] = smtp_user
    msg["To"] = to_addr
    msg["Cc"] = cc_addr
    msg["Subject"] = subject
    msg.set_content(body)

    for path in attachments:
        if not path or not os.path.exists(path):
            continue
        ctype, encoding = mimetypes.guess_type(path)
        if ctype is None:
            ctype = "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)
        with open(path, "rb") as f:
            data = f.read()
        msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=os.path.basename(path))

    # Use Gmail SMTP as example; change for other providers
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(smtp_user, smtp_pass)
        smtp.send_message(msg)

@app.route("/submit_assignment", methods=["POST"])
def submit_assignment():
    # 1) run selenium to fill the form and capture screenshot/pdf
    driver = setup_driver(headless=True)
    try:
        png_path, pdf_path = fill_form_and_capture(driver, answers_map={
            "Full name": "Tushar R Chandane",
            "Email": EMAIL_USER,
            "Resume link": "https://github.com/TUSHARXP-10",
            "Confirm availability": "Yes (10am-7pm)"
        })
    finally:
        driver.quit()

    # 2) build email body
    body = (
        "Dear Team,\n\n"
        "Please find attached my assignment submission for the Python (Selenium) task.\n\n"
        "Attachments:\n"
        "1) Confirmation screenshot (PNG/PDF)\n"
        "2) Source code: GitHub repository link (see repo)\n"
        "3) Brief documentation (README in repo)\n"
        "4) Resume (attached)\n"
        "5) Work samples:\n"
        "   - Portfolio (Mobile): https://universe-9446.vercel.app/\n"
        "   - Portfolio (OTT): https://ott-portfolio-vert.vercel.app/profile-selection\n"
        "   - GitHub: https://github.com/TUSHARXP-10\n\n"
        "I confirm my availability to work full time (10 AM to 7 PM) for the next 3-6 months.\n\n"
        "Regards,\n"
        "Tushar R Chandane\n"
        "Email: tusharchandane8@gmail.com\n"
    )

    attachments = [png_path, pdf_path, RESUME_PATH]
    try:
        send_email_with_attachments(EMAIL_USER, EMAIL_PASS, TO_ADDR, CC_ADDR, SUBJECT, body, attachments)
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500

    return jsonify({"status": "sent", "attachments": attachments})

if __name__ == "__main__":
    app.run(port=5000, debug=True)