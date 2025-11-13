import argparse, csv, logging, smtplib, time, os
from email.message import EmailMessage

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def load_recipients(path):
    rows = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return rows

def send_email(smtp_host, smtp_port, username, password, sender, recipient, subject, body, attachments=None):
    msg = EmailMessage()
    msg['From'] = sender
    msg['To'] = recipient
    msg['Subject'] = subject
    msg.set_content(body)
    # attachments
    if attachments:
        for ap in attachments:
            if not os.path.exists(ap):
                logger.warning('Attachment not found: %s', ap)
                continue
            with open(ap, 'rb') as f:
                data = f.read()
            maintype='application'
            subtype='octet-stream'
            msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=os.path.basename(ap))
    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
        server.starttls()
        server.login(username, password)
        server.send_message(msg)

def main():
    parser = argparse.ArgumentParser(description='Send emails from CSV')
    parser.add_argument('--smtp', default='smtp.gmail.com', help='SMTP host')
    parser.add_argument('--port', type=int, default=587, help='SMTP port')
    parser.add_argument('--from', dest='from_addr', required=True, help='Sender email address')
    parser.add_argument('--username', required=True, help='SMTP username (usually same as from)')
    parser.add_argument('--app-password', required=True, help='SMTP password or app password')
    parser.add_argument('--recipients', required=True, help='CSV file with recipients (columns: email,name)')
    parser.add_argument('--subject', required=True, help='Email subject (can include {name})')
    parser.add_argument('--body', required=True, help='Email body (can include {name})')
    parser.add_argument('--attach', action='append', help='File to attach (repeatable)')
    parser.add_argument('--interval', type=float, default=1.0, help='Seconds between sends to avoid throttling')
    parser.add_argument('--max-retries', type=int, default=3, help='Retries per message on failure')
    args = parser.parse_args()

    recipients = load_recipients(args.recipients)
    if not recipients:
        logger.error('No recipients found in CSV.')
        return
    for r in recipients:
        to = r.get('email') or r.get('Email') or ''
        name = r.get('name') or r.get('Name') or ''
        if not to:
            logger.warning('Skipping row without email: %s', r)
            continue
        body = args.body.format(name=name)
        subject = args.subject.format(name=name)
        attempts = 0
        while attempts < args.max_retries:
            try:
                send_email(args.smtp, args.port, args.username, args.app_password, args.from_addr, to, subject, body, attachments=args.attach)
                logger.info('Sent to %s', to)
                break
            except Exception as e:
                attempts += 1
                logger.warning('Failed to send to %s (attempt %d): %s', to, attempts, e)
                time.sleep(2 ** attempts)
        time.sleep(args.interval)

if __name__ == '__main__':
    main()
