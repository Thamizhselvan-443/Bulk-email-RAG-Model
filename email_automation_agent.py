import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

class EmailAutomationAgent:
    def __init__(self, smtp_server=None, smtp_port=None, sender_email=None, sender_password=None):
        self.smtp_server = smtp_server or os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(smtp_port or os.getenv("SMTP_PORT", 587))
        self.sender_email = sender_email or os.getenv("SENDER_EMAIL")
        self.sender_password = sender_password or os.getenv("SENDER_PASSWORD")

    def send_email(self, receiver_email, subject, body):
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = receiver_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

            print(f"✅ Email sent to {receiver_email}")
        except Exception as e:
            print(f"❌ Error sending email to {receiver_email}: {str(e)}")

    def send_bulk_emails(self, recipients_df, subject_template, body_template):
        for idx, row in recipients_df.iterrows():
            name = row.get('name', 'Participant')
            email = row.get('email')
            subject = subject_template.format(name=name)
            body = body_template.format(name=name)
            self.send_email(email, subject, body)

    def get_recipients_from_excel(self, file_path, email_col='email', name_col='name'):
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path, engine='openpyxl')
        return df[[name_col, email_col]].rename(columns={name_col:'name', email_col:'email'})
