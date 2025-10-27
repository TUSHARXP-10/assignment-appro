# Intershala - Selenium Assignment

## What this repo contains
- `selenium_fill.py` — automated Google Form filler (Selenium), captures screenshot (PNG) and attempt at PDF.
- `app.py` — Flask endpoint `/submit_assignment` that runs the selenium script and emails the attachments to:
    - To: tech@themedius.ai
    - CC: hr@themedius.ai
    - Subject: Python (Selenium) Assignment - Your Name
- `resume.pdf` — attach your resume file here.

## How to run (local)
1. Create & activate venv, install deps:

```
python -m venv venv
source venv/bin/activate    # Linux/macOS
venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

2. Create a `.env` file with:

```
EMAIL_USER=youremail@gmail.com
EMAIL_PASS=your_app_password
```

3. Run Flask:

```
python app.py
```

4. Trigger the flow (open in browser or use curl):

```
curl -X POST http://127.0.0.1:5000/submit_assignment
```

After success, the email will be sent (attachments included). Check console logs for status.

## Notes & Troubleshooting
- If Google shows a captcha or blocks automation, run `selenium_fill.py` with `headless=False` (set in `setup_driver`) to visually debug and manually finish.
- If your SMTP provider rejects login, use an app password or use a transactional email provider (SendGrid, Mailgun) and change `send_email_with_attachments`.
- Update answers in `selenium_fill.py` to match the exact form questions if the script doesn't detect inputs correctly.