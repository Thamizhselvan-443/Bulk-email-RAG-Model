# 🎤 RAG Email Assistant - Voice-Powered Email Automation

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org) [![Gemini AI](https://img.shields.io/badge/Gemini-AI-orange.svg)](https://ai.google.dev/) [![Whisper](https://img.shields.io/badge/OpenAI-Whisper-green.svg)](https://openai.com/research/whisper)

> 🚀 **A smart email assistant that listens to your voice, understands your intent, and sends professional emails automatically!**

## ✨ What This Does

Ever wanted to send emails just by speaking? This project makes it happen! Simply say something like *"Send workshop invitation to John"* and watch the magic:

1. 🎙️ **Listens** to your voice using Whisper AI
2. 🧠 **Understands** what you want using smart parsing
3. 👥 **Finds** the right contact with fuzzy name matching
4. ✍️ **Writes** a professional email using Google's Gemini AI
5. 📧 **Sends** it automatically via SMTP

## 🌟 Key Features

- **🗣️ Voice Commands**: Just speak naturally - no complex syntax needed
- **🤖 AI Email Generation**: Gemini creates professional, context-aware emails
- **🔍 Smart Name Matching**: Finds contacts even if you say the name slightly wrong
- **📊 RAG Knowledge Base**: Can reference information from your CSV files
- **🛡️ Robust Error Handling**: Graceful fallbacks when APIs are down
- **📁 Excel/CSV Integration**: Easy contact management

## 🏗️ Project Structure

```
📦 rag-email-assistant/
├── 📄 main.py                      # 🎯 Main CLI interface with voice loop
├── 📄 orchestrator.py              # 🎼 Coordinates all components
├── 📄 email_generator.py           # ✍️ Gemini-powered email drafting
├── 📄 email_automation_agent.py    # 📧 SMTP sending & contact management
├── 📄 voice_whisper.py            # 🎤 Voice recording & transcription
├── 📄 nlu_parser.py               # 🧠 Natural language understanding
├── 📄 rag_component.py            # 📚 Knowledge base integration
├── 📄 email_structuring_agent.py  # 📝 Alternative email generator
├── 📄 E_mail_LLM.py              # 🔧 Simple email utility
├── 📄 requirements.txt            # 📋 Dependencies
├── 📄 .env                        # 🔐 Your API keys (create this!)
└── 📄 README.md                   # 📖 This file
```

## 🚀 Quick Start

### 1️⃣ Clone & Setup
```bash
# Create your project folder
mkdir rag-email-assistant
cd rag-email-assistant

# Create virtual environment
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### 2️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 3️⃣ Create Your .env File
Create a `.env` file in your project root:

```env
# 🤖 AI API Keys
GEMINI_API_KEY=your_gemini_api_key_here
GOOGLE_API_KEY=your_google_api_key_here

# 📧 Email Settings
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password_here
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

# 📁 File Paths
EXCEL_FILE_PATH=path/to/your/contacts.csv

# 🎤 Voice Settings (optional)
WHISPER_MODEL=small
GEMINI_CHAT_MODEL=gemini-1.5-flash
```

### 4️⃣ Prepare Your Contacts File
Create a CSV or Excel file with your contacts:
```csv
name,email
John Smith,john.smith@email.com
Sarah Johnson,sarah.j@company.com
Mike Davis,mike.davis@gmail.com
```

### 5️⃣ Run the Assistant
```bash
python main.py
```

## 🎯 How to Use

1. **🎤 Start the program** - It will listen for 6 seconds
2. **🗣️ Speak your command** - Try: *"Send meeting reminder to Sarah"*
3. **✅ Confirm the match** - It will find Sarah Johnson from your contacts
4. **📧 Email sent!** - A professional email gets drafted and sent automatically

### 💬 Example Voice Commands
- *"Send workshop invitation to John"*
- *"Mail project update to Sarah Johnson"*
- *"Send meeting reminder to Mike"*
- *"Email birthday wishes to John Smith"*

## 🛠️ Getting Your API Keys

### 🤖 Google Gemini API Key
1. Go to [Google AI Studio](https://ai.google.dev/)
2. Click "Get API Key"
3. Create a new project or select existing
4. Copy your API key to `.env`

### 📧 Gmail App Password (Recommended)
1. Enable 2-factor authentication on your Gmail
2. Go to Google Account Settings → Security
3. Generate an "App Password" for "Mail"
4. Use this password in `.env` (not your regular password)

## 📋 Dependencies Explained

- **🤖 google-generativeai**: Powers the AI email generation
- **🧠 langchain-google-genai**: Advanced AI integrations
- **🎤 openai-whisper**: Converts your voice to text
- **🔊 sounddevice**: Records audio from your microphone
- **🔍 rapidfuzz**: Smart fuzzy name matching
- **📊 pandas**: Handles CSV/Excel contact files
- **📚 faiss-cpu**: Vector database for knowledge retrieval

## 🎛️ Advanced Configuration

### 🎤 Voice Settings
```python
# In voice_whisper.py, adjust these:
duration=6          # Recording length (seconds)
language="en"       # Language code
WHISPER_MODEL="small"  # tiny/base/small/medium/large
```

### 🤖 AI Settings
```python
# In email_generator.py:
model_name="gemini-1.5-flash"  # Faster, cheaper
# or
model_name="gemini-1.5-pro"    # More capable
```

### 📧 SMTP Settings
Works with Gmail, Outlook, Yahoo, and most email providers:
```env
# Gmail (default)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

# Outlook
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
```

## 🐛 Troubleshooting

### 🎤 Microphone Issues
- **Windows**: Check microphone permissions in Settings
- **macOS**: Allow Terminal/Python microphone access in System Preferences
- **Linux**: Install `portaudio19-dev` if sounddevice fails

### 📧 Email Sending Problems
- ❌ **"Authentication failed"**: Use App Password, not regular password
- ❌ **"Connection refused"**: Check firewall/antivirus SMTP blocking
- ❌ **"Less secure apps"**: Enable App Passwords instead

### 🤖 AI API Issues
- ❌ **Quota exceeded**: Check your Google AI Studio usage limits
- ❌ **Invalid API key**: Regenerate key in Google AI Studio
- ❌ **Rate limited**: The code has built-in retries and fallbacks

### 🔍 Name Matching Issues
- The fuzzy matcher is quite forgiving - "Jon" will find "John Smith"
- If it's not matching, check your CSV file formatting
- Names are case-insensitive and handle extra spaces

## 🛡️ Security Best Practices

- ✅ **Never commit `.env` to version control**
- ✅ **Use App Passwords instead of regular passwords**
- ✅ **Regularly rotate your API keys**
- ✅ **Review generated emails before auto-sending (add confirmation)**
- ✅ **Limit contact file access permissions**

## 🔮 Future Enhancements

- 📱 **Web Interface**: Browser-based UI instead of CLI
- 🌍 **Multi-language**: Support for non-English voice commands
- 📎 **Attachments**: Add files to emails automatically
- 🎯 **Smart Templates**: Learn from your email patterns
- 📅 **Calendar Integration**: Schedule emails for later
- 🔔 **Notifications**: Desktop alerts for sent emails

## 🤝 Contributing

Found a bug or have an idea? Feel free to:
1. 🐛 **Report issues**
2. 💡 **Suggest features** 
3. 🔧 **Submit pull requests**
4. ⭐ **Star the project** if you find it useful!

## 📄 License

Copyright (c) 2025 Thamizhselvan M

All rights reserved. 

This software is proprietary. Unauthorized distribution is strictly prohibited.


### 💫 Made with ❤️ and AI

*Built using Google's Gemini AI, OpenAI's Whisper, and a lot of Python magic!*

🎉 **Happy emailing!** 📧
