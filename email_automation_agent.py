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

        if not self.sender_email or not self.sender_password:
            raise ValueError("Sender email or password not provided. Set in .env or pass as argument.")

    def send_email(self, receiver_email, subject, body):
        """Send an email to a single recipient"""
        try:
            msg = MIMEMultipart()
            msg["From"] = self.sender_email
            msg["To"] = receiver_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

            print(f"✅ Email sent to {receiver_email}")
        except Exception as e:
            print(f"❌ Error sending email to {receiver_email}: {str(e)}")

    def get_recipients_from_excel(self, file_path, email_col="email", name_col="name"):
        """Read recipients from CSV or Excel with error handling"""
        import os

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            if file_path.lower().endswith(".csv"):
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path, engine="openpyxl")

            # Validate columns
            if name_col not in df.columns or email_col not in df.columns:
                raise ValueError(f"Columns '{name_col}' or '{email_col}' not found in file.")

            return df[[name_col, email_col]].rename(columns={name_col: "name", email_col: "email"})
        except Exception as e:
            raise Exception(f"Error reading file: {str(e)}")

    def get_recipient_by_name(self, file_path, target_name, email_col="email", name_col="name"):
        """Get email by recipient name (case-insensitive)"""
        try:
            df = self.get_recipients_from_excel(file_path, email_col, name_col)
            person = df[df["name"].str.lower() == target_name.lower()]
            if not person.empty:
                return person.iloc[0]["email"]
            return None
        except Exception as e:
            print(f"❌ Error getting recipient by name: {str(e)}")
            return None
