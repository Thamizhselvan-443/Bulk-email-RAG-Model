# email_generator.py
import os
import json
import time
import google.generativeai as genai


class EmailGenerator:
    def __init__(self, api_key=None, model_name=None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")
        genai.configure(api_key=self.api_key)

        # prefer flash model for speed/cost
        self.model_name = model_name or os.getenv("GEMINI_CHAT_MODEL", "gemini-1.5-flash")
        self.model = genai.GenerativeModel(self.model_name)

    def _extract_text(self, response):
        """Robust extraction from various Gemini response shapes."""
        try:
            # newer simple text property
            if hasattr(response, "text") and response.text:
                return response.text
        except Exception:
            pass

        try:
            # older / detailed shape
            return response.candidates[0].content.parts[0].text.strip()
        except Exception:
            pass

        # last resort
        try:
            return str(response)
        except Exception:
            return ""

    def _generate_with_gemini(self, prompt):
        """Call Gemini and return text (raises exception on failures)."""
        resp = self.model.generate_content(prompt)
        return self._extract_text(resp)

    def generate_email(self, user_query, recipient_name=None, tone=None):
        """Returns (subject, body). If Gemini fails (quota), returns a sensible fallback draft."""
        # System + instruction prompt. Request JSON only to ease parsing.
        system = (
            "You are a professional email-writing assistant. "
            "Given a user instruction, produce a JSON object with exactly two keys: "
            "\"subject\" and \"body\". "
            "Subject should be short (<= 80 chars). Body should be a courteous, complete email "
            "with greeting, two short paragraphs (reason + details), closing and signature placeholder. "
            "If details (date/time/venue) are missing, include placeholders like [Date], [Time], [Venue]."
        )

        examples = """
        Example:
        Input: "Send an email to Alice to invite her to the department seminar on Friday at 3pm."
        Output: {"subject":"Invitation: Department Seminar on Friday at 3 PM","body":"Dear Alice,\\n\\nWe would like to invite you to the department seminar taking place on [Date] at 3 PM in [Venue]. We hope you can attend and share your insights.\\n\\nPlease let us know if you are available.\\n\\nBest regards,\\n[Your Name]"}
        """

        # Build user prompt
        prompt_lines = [system, examples]
        prompt_lines.append(f'User instruction: "{user_query}"')
        if recipient_name:
            prompt_lines.append(f"Recipient name: {recipient_name}")
        if tone:
            prompt_lines.append(f"Tone: {tone}")
        prompt_lines.append("Return only valid JSON (no additional commentary).")
        full_prompt = "\n\n".join(prompt_lines)

        # Try Gemini call with retries for transient rate limits
        for attempt in range(3):
            try:
                text = self._generate_with_gemini(full_prompt)

                # parse JSON
                try:
                    parsed = json.loads(text)
                    subject = parsed.get("subject", "").strip()
                    body = parsed.get("body", "").strip()
                    if subject and body:
                        return subject, body
                except json.JSONDecodeError:
                    # fallback: if model returned raw subject/body, attempt simple parsing
                    # try to split at first newline
                    lines = text.strip().splitlines()
                    if lines:
                        subject = lines[0].strip()
                        body = "\n".join(lines[1:]).strip() if len(lines) > 1 else ""
                        if subject and body:
                            return subject, body

                    # if parsing failed, raise to try retry/fallback
                    raise ValueError("Could not parse Gemini output as JSON")
            except Exception as e:
                msg = str(e).lower()
                # if a quota/rate-limit style error, break and fallback immediately
                if "quota" in msg or "rate" in msg or "429" in msg:
                    break
                # else short backoff and retry
                time.sleep(1 + attempt * 2)
                last_exc = e  # noqa: F841

        # If we get here, Gemini failed or returned unparsable result -> fallback generator
        return self._fallback_generate(user_query, recipient_name)

    def _fallback_generate(self, user_query, recipient_name=None):
        """
        Simple local fallback: create a reasonable subject+body from keywords.
        Not as rich as Gemini but avoids sending error text to recipients.
        """
        # Attempt to infer event type from query (very simple heuristics)
        q = user_query.lower()

        if "workshop" in q:
            subj = "Invitation: Workshop"
            body = (
                f"Dear {recipient_name or '[Name]'},\n\n"
                "We are pleased to invite you to our upcoming workshop. Please join us on [Date] at [Venue]. "
                "We will cover practical topics and hands-on sessions. Please confirm your availability.\n\n"
                "Regards,\n[Your Name]"
            )
        elif "inaugur" in q or "inauguration" in q:
            subj = "Invitation: Inauguration Function"
            body = (
                f"Dear {recipient_name or '[Name]'},\n\n"
                "We are delighted to invite you to the inauguration function of our club. The details are as follows: [Date], [Time], [Venue]. "
                "We would be honoured by your presence.\n\nRegards,\n[Your Name]"
            )
        elif "remind" in q or "reminder" in q:
            subj = f"Reminder: {recipient_name or 'Event'}"
            body = (
                f"Dear {recipient_name or '[Name]'},\n\n"
                "This is a friendly reminder about the upcoming event. Please see details: [Date], [Time], [Venue].\n\n"
                "Regards,\n[Your Name]"
            )
        else:
            # Generic
            subj = f"Regarding: {recipient_name or 'Invitation'}"
            body = (
                f"Dear {recipient_name or '[Name]'},\n\n"
                f"I am writing regarding the following: {user_query}. Please let me know if you can join / confirm. "
                "Details: [Date], [Time], [Venue].\n\nRegards,\n[Your Name]"
            )

        return subj, body
