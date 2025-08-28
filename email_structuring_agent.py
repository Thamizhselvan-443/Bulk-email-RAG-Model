import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


class EmailStructuringAgent:
    def __init__(self, model_name=None, api_key=None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = model_name or os.getenv("GEMINI_CHAT_MODEL", "gemini-1.5-pro")

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set in .env")

        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)

    def _safe_extract_text(self, response):
        try:
            return response.candidates[0].content.parts[0].text.strip()
        except Exception:
            return "N/A"

    def generate_email(self, subject_prompt, body_prompt):
        try:
            subject_resp = self.model.generate_content(subject_prompt)
            body_resp = self.model.generate_content(body_prompt)

            subject = self._safe_extract_text(subject_resp)
            body = self._safe_extract_text(body_resp)
        except Exception as e:
            subject, body = "Error generating subject", f"Error: {str(e)}"

        return subject, body
