import os
from dotenv import load_dotenv
from orchestrator import RAGEmailOrchestrator

load_dotenv()

excel_file_path = r"E:\RAG_Model\dummymail.csv"  # Update path
smtp_config = {"smtp_server": "smtp.gmail.com", "smtp_port": 587}

if __name__ == "__main__":
    orchestrator = RAGEmailOrchestrator(
        excel_file_path=excel_file_path,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        smtp_config=smtp_config
    )

    subject = "Workshop Invitation - AI Club"
    body_template = """
    Dear {name},

    We are excited to invite you to our upcoming workshop on AI and Machine Learning.
    Date: 5th September 2025
    Venue: Kings Engineering College, Avadi

    This session will be hands-on and interactive. We would be delighted by your participation.

    Regards,
    AI Club Team
    """

    orchestrator.send_emails(subject, body_template)
    print("✅ All emails sent successfully!")
