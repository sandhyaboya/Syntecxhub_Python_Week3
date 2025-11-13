# Email Sender Bot

**Description**
Script to send automated emails with attachments using `smtplib` and `email`.
Reads recipient list from CSV and sends personalized messages.

**Files**
- `send_emails.py` : Main script.
- `requirements.txt`

**Usage**
```bash
python send_emails.py --smtp smtp.gmail.com --port 587 --from you@example.com --app-password APP_PASSWORD --recipients recipients.csv --subject "Report" --body "Hello {name}," --attach report.pdf
```

**Security note**
- Prefer using an app password or environment variable rather than hard-coding credentials.
