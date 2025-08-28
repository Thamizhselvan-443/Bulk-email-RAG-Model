# nlu_parser.py
import os
import re
import json
import time
import google.generativeai as genai  # or replace with your LLM client


class NLUParser:
    def __init__(self, api_key=None, model_name=None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not set")
        genai.configure(api_key=self.api_key)

        self.model_name = model_name or os.getenv("GEMINI_CHAT_MODEL", "gemini-1.5-flash")
        self.model = genai.GenerativeModel(self.model_name)

    # ---------- Fast regex-based extractor ----------
    def regex_extract(self, query: str):
        q = query.strip()
        patterns = [
            r"send (?:an |a )?mail(?:s)? to (?P<name>[\w\s\-']+?)(?: for (?P<context>.*))?$",
            r"send (?:an |a )?email to (?P<name>[\w\s\-']+?)(?: about (?P<context>.*))?$",
            r"mail (?P<name>[\w\s\-']+?) (?:about|for) (?P<context>.*)$",
            r"to (?P<name>[\w\s\-']+?),? (?P<context>.*)$",  # "to John, please ..."
        ]
        for p in patterns:
            m = re.search(p, q, flags=re.I)
            if m:
                name = (m.group("name") or "").strip()
                context = (m.group("context") or "").strip()
                return {"recipients": [name] if name else [], "context": context}

        # If nothing matched
        return None

    # ---------- LLM-based extractor (requests JSON) ----------
    def _extract_text(self, response):
        try:
            if hasattr(response, "text") and response.text:
                return response.text
        except Exception:
            pass
        try:
            return response.candidates[0].content.parts[0].text.strip()
        except Exception:
            return str(response)

    def llm_extract(self, query: str, retries=2):
        system = (
            "You are a JSON extractor. Given a user's short instruction in natural language, "
            "extract recipient names and the message context. Return only JSON with keys: "
            "\"recipients\" (array of strings), \"context\" (short summary), "
            "\"details\" (object with optional date,time,venue,topic), and \"tone\" ('formal'|'informal'|'neutral')."
            " If a value is unknown, use empty string or empty object/array."
        )

        example = """
        Example:
        Input: "Send an email to Alice inviting her to the AI workshop next Friday at 3pm in the seminar hall."
        Output: {"recipients":["Alice"], "context":"Invite to AI workshop", "details":{"date":"next Friday","time":"3pm","venue":"seminar hall","topic":"AI workshop"}, "tone":"formal"}
        """

        prompt = f'{system}\n\nUser input: "{query}"\n\n{example}\n\nReturn JSON only.'

        # try a few times
        for i in range(retries + 1):
            try:
                resp = self.model.generate_content(prompt)
                text = self._extract_text(resp)

                # attempt to find JSON substring if model adds commentary
                json_text = self._find_json(text)
                if json_text:
                    parsed = json.loads(json_text)
                    # normalize keys
                    return {
                        "recipients": parsed.get("recipients", []),
                        "context": parsed.get("context", "").strip(),
                        "details": parsed.get("details", {}),
                        "tone": parsed.get("tone", "neutral"),
                    }

                # If parsing failed, try a simple heuristic parse
                break
            except Exception as exc:
                last_exc = exc  # noqa: F841
                time.sleep(1 + i * 2)

        # If LLM failed parsing, return None
        return None

    def _find_json(self, text: str):
        # Attempt to extract first {...} JSON block
        m = re.search(r"\{.*\}", text, flags=re.S)
        return m.group(0) if m else None

    # ---------- Public extractor: try regex -> LLM -> heuristic ----------
    def extract(self, query: str):
        # first try regex quick parse
        r = self.regex_extract(query)
        if r and r.get("recipients"):
            return r

        # fallback to LLM parsing
        r2 = self.llm_extract(query)
        if r2:
            return r2

        # final naive heuristic: look for 'to <name>' substring
        m = re.search(r"\bto\s+([A-Z][\w\s\-']+)", query, flags=re.I)
        if m:
            name = m.group(1).strip()
            # context is query minus the 'to name' phrase
            context = re.sub(re.escape(m.group(0)), "", query, flags=re.I).strip()
            return {"recipients": [name], "context": context, "details": {}, "tone": "neutral"}

        # give up
        return {"recipients": [], "context": query.strip(), "details": {}, "tone": "neutral"}
