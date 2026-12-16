from email.message import EmailMessage
import os
import smtplib
import ssl


def compose(to, package):
    msg = EmailMessage()
    msg['From'] = os.environ['SMTP_USER']
    msg['To'] = to
    msg['Subject'] = package['subject']
    msg.set_content(package['body'])
    msg.add_attachment(package['report'].encode(), maintype='text', subtype='markdown',
                       filename='lesson.md')
    return msg


def send(to, package):
    msg = compose(to, package)
    with smtplib.SMTP_SSL(os.environ['SMTP_HOST'],int(os.getenv('SMTP_PORT','465')),
                          context=ssl.create_default_context(),timeout=25) as smtp:
        smtp.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD'])
        smtp.send_message(msg)
