from email_structuring_agent import EmailStructuringAgent
from email_automation_agent import EmailAutomationAgent

class RAGEmailOrchestrator:
    def __init__(self, excel_file_path, google_api_key, smtp_config=None):
        self.recipients_file = excel_file_path
        self.email_structurer = EmailStructuringAgent(api_key=google_api_key)
        self.email_sender = EmailAutomationAgent(
            smtp_server=smtp_config.get('smtp_server') if smtp_config else None,
            smtp_port=smtp_config.get('smtp_port') if smtp_config else None
        )

    def send_emails(self, subject, body_template):
        recipients_df = self.email_sender.get_recipients_from_excel(self.recipients_file)
        self.email_sender.send_bulk_emails(recipients_df, subject, body_template)
