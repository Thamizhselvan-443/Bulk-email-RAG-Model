# orchestrator.py
from email_generator import EmailGenerator
from email_automation_agent import EmailAutomationAgent
from rapidfuzz import process, fuzz


# ---------------- Utility Functions ---------------- #
def normalize_spelled_name(s: str) -> str:
    """Normalize a name by removing spaces, hyphens, and lowering case."""
    return s.replace(" ", "").replace("-", "").lower()


def match_name_to_contacts(parsed_name, contacts_names, threshold=65):
    """
    Fuzzy match parsed name to contact list. Returns the best match if above threshold, else None.
    """
    if not parsed_name:
        return None

    # Normalize query
    norm_query = normalize_spelled_name(parsed_name)
    normalized_contacts = [normalize_spelled_name(n) for n in contacts_names]

    # Direct normalization check
    if norm_query in normalized_contacts:
        idx = normalized_contacts.index(norm_query)
        return contacts_names[idx]

    # Fuzzy match using token_sort_ratio
    best = process.extractOne(parsed_name, contacts_names, scorer=fuzz.token_sort_ratio)
    if best and best[1] >= threshold:
        return best[0]

    # Try normalized fuzzy match
    best2 = process.extractOne(norm_query, normalized_contacts, scorer=fuzz.ratio)
    if best2 and best2[1] >= threshold:
        idx = normalized_contacts.index(best2[0])
        return contacts_names[idx]

    return None


# ---------------- Orchestrator Class ---------------- #
class RAGEmailOrchestrator:
    def __init__(self, excel_file_path, google_api_key, smtp_config=None, **kwargs):
        self.excel_file_path = excel_file_path
        self.google_api_key = google_api_key
        self.smtp_config = smtp_config or {}

        # initialize email sender
        self.email_sender = EmailAutomationAgent(
            smtp_server=self.smtp_config.get("smtp_server"),
            smtp_port=self.smtp_config.get("smtp_port"),
            sender_email=self.smtp_config.get("sender_email"),
            sender_password=self.smtp_config.get("sender_password"),
        )

        # initialize email generator
        self.email_generator = EmailGenerator(api_key=self.google_api_key)

    def create_email_from_query(self, user_query, recipient_name=None, tone=None):
        """Return subject, body generated from query (does NOT send)"""
        return self.email_generator.generate_email(user_query, recipient_name, tone)

    def send_email_to(self, recipient_email, subject, body):
        """Send using your existing SMTP agent"""
        return self.email_sender.send_email(recipient_email, subject, body)


# ---------------- Example Run ---------------- #
if __name__ == "__main__":
    smtp_config = {
        "smtp_server": "smtp.gmail.com",
        "smtp_port": 587,
        "sender_email": "your_email@gmail.com",
        "sender_password": "your_app_password",
    }

    orchestrator = RAGEmailOrchestrator(
        excel_file_path="contacts.xlsx",
        google_api_key="YOUR_GOOGLE_API_KEY",
        smtp_config=smtp_config,
    )

    # Example query
    subject, body = orchestrator.create_email_from_query(
        "Write a professional follow-up email about project status",
        recipient_name="John Doe",
        tone="formal",
    )
    orchestrator.send_email_to("recipient@example.com", subject, body)
