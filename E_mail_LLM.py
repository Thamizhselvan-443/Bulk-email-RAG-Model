import os
import google.generativeai as genai
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

class EmailStructuringAgent:
    def __init__(self):
        # Configure Gemini
        api_key = os.getenv("GEMINI_API_KEY")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-1.5-pro")  # or gemini-1.5-flash

    def generate_email(self, subject_prompt, body_prompt):
        """
        Generate subject and body for email using Gemini
        """
        subject_response = self.model.generate_content(subject_prompt)
        body_response = self.model.generate_content(body_prompt)

        subject = subject_response.text.strip() if subject_response else "No Subject"
        body = body_response.text.strip() if body_response else "No Body"

        return subject, body


class EmailAutomationAgent:
    def __init__(self):
        # Get SMTP credentials from .env
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.sender_email = os.getenv("SENDER_EMAIL")
        self.sender_password = os.getenv("SENDER_PASSWORD")

    def send_email(self, receiver_email, subject, body):
        """
        Send an email using SMTP
        """
        try:
            # Build the message
            msg = MIMEMultipart()
            msg["From"] = self.sender_email
            msg["To"] = receiver_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))

            # Connect to SMTP
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, receiver_email, msg.as_string())

            print(f"✅ Email sent successfully to {receiver_email}!")

        except Exception as e:
            print(f"❌ Error sending email: {e}")


if __name__ == "__main__":
    # Example usage
    email_agent = EmailStructuringAgent()
    auto_agent = EmailAutomationAgent()

    subject, body = email_agent.generate_email(
        "Write a professional subject for inviting students to an AI workshop",
        "Write a polite invitation body for students to attend an AI workshop on Sept 5 at 10 AM in the seminar hall"
    )

    # Replace with receiver email
    receiver = "receiver@example.com"
    auto_agent.send_email(receiver, subject, body)
