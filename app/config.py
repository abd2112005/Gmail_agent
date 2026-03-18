import os
from dotenv import load_dotenv

# Load variables from the local .env file into the environment.
load_dotenv()

# Read the OpenAI API key from the environment.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Read the Gmail OAuth credentials path from the environment.
# If it is missing, default to credentials/credentials.json.
GMAIL_CREDENTIALS_PATH = os.getenv(
    "GMAIL_CREDENTIALS_PATH",
    "credentials/credentials.json"
)

# This file will be created automatically after the first successful
# Gmail OAuth login and stores the user's access/refresh token locally.
TOKEN_PATH = "token.json"