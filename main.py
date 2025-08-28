import os
import re
from dotenv import load_dotenv
from orchestrator import RAGEmailOrchestrator, match_name_to_contacts
from voice_whisper import listen_whisper
import pandas as pd

# If you have a TTS speak() already (pyttsx3), keep using it.
# If not, this fallback no-op avoids crashes.
try:
    from voice_helper import speak  # your existing TTS
except Exception:
    def speak(_):
        pass


load_dotenv()

# ---------- Config ----------
# Use a raw string for Windows paths
excel_file_path = os.getenv("EXCEL_FILE_PATH", r"D:\RAG\dummymail.csv")

smtp_config = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": os.getenv("SENDER_EMAIL"),
    "sender_password": os.getenv("SENDER_PASSWORD"),
}

# Initialize orchestrator (uses your Gemini key for email drafting)
orchestrator = RAGEmailOrchestrator(
    excel_file_path=excel_file_path,
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    smtp_config=smtp_config,
)

# Load recipient list once
if excel_file_path.lower().endswith(".csv"):
    recipients_df = pd.read_csv(excel_file_path)
else:
    import openpyxl  # ensure installed if using xlsx
    recipients_df = pd.read_excel(excel_file_path, engine="openpyxl")

# Expect columns: name, email
available_names = recipients_df["name"].astype(str).tolist()

print("🤖 RAG Email Assistant (Whisper + Fuzzy Matching) is running…")
print("Speak a command or type when prompted. Say 'exit' to quit.")
print("Example: 'Send AI workshop invite to John'\n")



while True:
    # 1) Voice first (6 seconds), fallback to typing
    query = listen_whisper(duration=6) or input("Your query (or 'exit'): ").strip()

    # 2) Exit
    clean_query = re.sub(r"[^\w\s]", "", query).strip().lower()  # remove punctuation like "." or "!"
    if clean_query in ["exit", "quit", "stop"]:
        speak("Exiting now. Goodbye!")
        print("👋 Exiting…")
        break

    # 3) Basic parse: “… to <Name>”
    if "to" in query.lower():
        try:
            raw_name = query.split("to")[-1].strip()
            print(f"🎤 You said name: {raw_name}")
            speak(f"You said {raw_name}. Let me check.")

            # ✅ Use RapidFuzz fuzzy matcher from orchestrator.py
            matched_name = match_name_to_contacts(raw_name, available_names)
            if not matched_name:
                print(f"❌ No close match found for: {raw_name}")
                speak(f"Sorry, I could not find a recipient similar to {raw_name}.")
                continue

            print(f"✅ Matched recipient: {matched_name}")
            speak(f"Matched recipient {matched_name}. Sending email now.")

            # Draft subject & body automatically based on full query
            subject, body = orchestrator.create_email_from_query(
                user_query=query,
                recipient_name=matched_name,
                tone="professional",
            )

            # Get recipient email from Excel
            recipient_email = recipients_df.loc[
                recipients_df["name"] == matched_name, "email"
            ].values[0]

            orchestrator.send_email_to(recipient_email, subject, body)
            speak(f"Email sent successfully to {matched_name}")
        except Exception as e:
            print(f"❌ Error processing query: {e}")
            speak("There was an error while sending the email.")
    else:
        print("❌ Query format not recognized. Use 'Send ... to <Name>'")
        speak("Query format not recognized. Please say Send followed by the name.")
