# AI Email Automation Agent

An agentic AI email assistant that connects to Gmail, reads unread emails, analyzes them using an LLM, and generates structured decisions and reply drafts.

This project demonstrates a full observe → reason → act workflow using real-world APIs.

---

## Features

* Gmail OAuth authentication
* Fetch unread emails from inbox
* LLM-based email understanding and classification
* Structured decision outputs (category, priority, action)
* Automatic reply draft generation
* Gmail draft creation (human-in-the-loop, no auto-send)
* Safe and explainable AI decisions

---

## How It Works

The system follows an agentic pipeline:

```
Gmail API → Email Parser → AI Agent → Decision → Gmail Draft
```

### Step-by-step:

1. Connects to Gmail using OAuth
2. Fetches unread emails
3. Parses sender, subject, snippet, and body
4. Sends email content to an LLM
5. Receives structured output:

   * category
   * priority
   * action
   * reasoning
   * draft reply
6. If action = `reply`, creates a Gmail draft automatically

---

## Example Output

```
EMAIL
From: recruiter@company.com
Subject: Interview Invitation

AI DECISION
Category: job/internship
Priority: high
Action: reply
Reason: Time-sensitive interview opportunity.

Draft Reply:
Thank you for your email. I would be happy to schedule an interview...
```

---

## Tech Stack

* Python
* OpenAI API (LLM reasoning)
* Gmail API (OAuth + email access)
* Pydantic (data validation)
* OAuth 2.0 (authentication)

---

## Setup Instructions

### 1. Clone the repository

```
git clone https://github.com/YOUR_USERNAME/ai-email-agent.git
cd ai-email-agent
```

---

### 2. Create a virtual environment

```
python -m venv venv
```

Activate it:

#### Windows PowerShell

```
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

#### Windows CMD

```
venv\Scripts\activate.bat
```

---

### 3. Install dependencies

```
pip install -r requirements.txt
```

---

### 4. Configure environment variables

Create a `.env` file based on `.env.example`:

```
OPENAI_API_KEY=your_openai_api_key_here
GMAIL_CREDENTIALS_PATH=credentials/credentials.json
```

---

### 5. Add Gmail OAuth credentials

* Go to Google Cloud Console
* Enable Gmail API
* Create OAuth Client (Desktop App)
* Download JSON

Place it here:

```
credentials/credentials.json
```

---

### 6. Run the application

```
python -m app.main
```

On first run:

* A browser will open
* Log into Gmail
* Grant permissions
* `token.json` will be created automatically

---

## Security Notes

* `.env` is not committed to GitHub
* `credentials.json` is not committed
* `token.json` is local only
* Drafts are created instead of auto-sending emails

---

## Design Decisions

* Human-in-the-loop: AI suggests replies but does not send emails automatically
* Structured outputs: Ensures consistent and reliable agent decisions
* Scope control: Uses Gmail API permissions safely
* Modular architecture: Easy to extend and scale

---

## Future Improvements

* Web dashboard (Streamlit or React)
* Email history and logging system
* Multi-agent architecture (classifier + responder)
* Auto-labeling emails
* Background job processing (Celery / Redis)
* Smart filtering (OTP / no-reply / spam detection)

---

## Why This Project Matters

This project demonstrates:

* Real-world API integration (Gmail + LLM)
* Agent-based system design
* AI-driven automation workflows
* Safe deployment patterns (human approval layer)

---


## If you like this project

Give it a star and feel free to fork and extend it.
