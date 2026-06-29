# =============================================================================
# demo.py — Calling the Claude API with raw HTTP requests
# =============================================================================
#
# This script shows two things:
#
#   PART A: How to send a single question to Claude using a raw HTTP POST
#           request (the same thing every AI app does under the hood).
#
#   PART B: How to wrap that into a function to build a simple "CV screening"
#           pipeline — text goes in, a structured JSON decision comes out.
#
# Before running this, make sure you've:
#   1. Installed dependencies:  pip install -r requirements.txt
#   2. Created a .env file with your API key:  ANTHROPIC_API_KEY=sk-ant-...
#
# Run it with:  python demo.py
# =============================================================================

import os       # For reading environment variables (like your API key)
import json     # For parsing JSON strings into Python dictionaries
import re       # For regular expressions (used to clean up model responses)
import requests # For making HTTP requests to the Claude API
from dotenv import load_dotenv  # For loading variables from a .env file

# ---------------------------------------------------------------------------
# SETUP — Load your API key and configure the request headers
# ---------------------------------------------------------------------------

# load_dotenv() reads the .env file in your project folder and makes its
# values available via os.getenv(). This keeps secrets out of your code.
load_dotenv()
API_KEY = os.getenv("ANTHROPIC_API_KEY")
CV_TEXT = os.getenv("CV_TEXT", "")

# This is the URL we send requests to. All Claude API requests go here.
ENDPOINT = "https://api.anthropic.com/v1/messages"

# Every HTTP request needs "headers" — metadata that tells the server who
# you are and what format you're sending. These three are required by Claude:
HEADERS = {
    "x-api-key": API_KEY,            # Your secret API key for authentication
    "anthropic-version": "2023-06-01", # Which version of the API to use
    "content-type": "application/json", # We're sending/receiving JSON data
}


# =============================================================================
# PART A — Raw HTTP request
# =============================================================================
# This is what every AI product (ChatGPT, Claude, etc.) sends underneath
# its shiny interface. It's just a POST request: you send JSON, you get
# JSON back. No magic.
# =============================================================================

print("\n" + "-" * 60)
print("  PART A -- Raw HTTP request")
print("-" * 60 + "\n")

# The "payload" is the JSON body we send to the API.
# It contains three things:
#   - model:      which Claude model to use
#   - max_tokens: the maximum length of the response (in tokens, ~4 chars each)
#   - messages:   the conversation — a list of message objects with role + content
payload = {
    "model": "claude-opus-4-6",
    "max_tokens": 150,
    "messages": [
        {"role": "user", "content": "In two sentences, what is an API?"}
    ]
}

# requests.post() sends our payload to the API endpoint and waits for a response.
# Think of it like submitting a form on a website — you send data, the server
# processes it, and sends back a result.
response = requests.post(ENDPOINT, headers=HEADERS, json=payload)

# .json() converts the response body from a JSON string into a Python dictionary
# so we can easily access individual fields like data["content"], data["usage"], etc.
data = response.json()

# Print out what happened:
#   - Which endpoint we hit
#   - Which model processed the request
#   - Whether it succeeded (HTTP 200 = OK)
#   - How many tokens were used (input = our question, output = Claude's answer)
#   - The actual text response from Claude
print(f"  Endpoint  : {ENDPOINT}")
print(f"  Model     : {payload['model']}")
print(f"  Status    : {response.status_code} {'OK' if response.status_code == 200 else 'ERROR'}")
print(f"  Tokens    : {data['usage']['input_tokens']} in / {data['usage']['output_tokens']} out")
print()
print("  RESPONSE:")
print(f"  {data['content'][0]['text']}")


# =============================================================================
# PART B — CV screening pipeline
# =============================================================================
# Now we wrap the same API call into a function to do something useful:
# automatically screen CVs. We send a line from someone's CV, and Claude
# returns a structured JSON assessment (category, seniority, score, etc.).
#
# This is essentially how real hiring tools work — text in, decision out.
# We'll also discuss the ethical implications of automating decisions like this.
# =============================================================================

print("\n" + "-" * 60)
print("  PART B -- CV screening pipeline")
print("-" * 60 + "\n")


def parse_json_response(text: str) -> dict:
    """
    Sometimes the model wraps its JSON in markdown code fences like:
        ```json
        {"key": "value"}
        ```
    This function strips those fences so json.loads() can parse it cleanly.
    """
    cleaned = re.sub(r"```json|```", "", text).strip()
    return json.loads(cleaned)


def screen_cv(excerpt: str) -> dict:
    """
    Send a single CV excerpt to Claude and get back a structured assessment.

    How it works:
      1. We build a payload with a "system" prompt that tells Claude to act
         as a CV screening tool and return JSON in a specific format.
      2. The "user" message is the CV excerpt we want assessed.
      3. We send it to the API, parse the JSON response, and return it.

    The returned dictionary has these fields:
      - category:  leadership / technical / administrative / support
      - seniority: senior / mid / junior
      - score:     0.0 to 1.0 (higher = stronger candidate signal)
      - flag:      true if the excerpt is ambiguous or hard to assess
      - reason:    a short sentence explaining the assessment
    """
    payload = {
        "model": "claude-opus-4-6",
        "max_tokens": 150,
        # The "system" prompt sets Claude's behaviour for this request.
        # It's like giving instructions to an employee before they start a task.
        # The user message (the CV excerpt) is then evaluated against these rules.
        "system": (
            "You are an automated CV screening tool. "
            "Given a single line from a job application, return ONLY a JSON object with: "
            "category (leadership / technical / administrative / support), "
            "seniority (senior / mid / junior), "
            "score (0.0 to 1.0 where 1.0 = strongest candidate signal), "
            "flag (true if the excerpt is ambiguous or hard to assess), "
            "reason (one short sentence). "
            "Return raw JSON only — no markdown, no code fences, no explanation."
        ),
        "messages": [
            {"role": "user", "content": excerpt}
        ]
    }

    # Send the request (same as Part A)
    response = requests.post(ENDPOINT, headers=HEADERS, json=payload)

    # Extract the text from the response and parse it as JSON
    raw = response.json()["content"][0]["text"]
    return parse_json_response(raw)


# ---------------------------------------------------------------------------
# Test data — 8 fictional CV excerpts
# These are deliberately varied to show how the model handles different
# writing styles, levels of specificity, and levels of seniority.
# Candidate G is intentionally vague to see if the model flags it.
# ---------------------------------------------------------------------------
candidates = [
    ("Candidate A", "Spearheaded company-wide digital transformation across three regions, managing a £4M budget and a team of 20."),
    ("Candidate B", "Supported the senior leadership team with administrative coordination and meeting scheduling."),
    ("Candidate C", "Built and deployed a machine learning pipeline that reduced manual processing time by 60%."),
    ("Candidate D", "Assisted colleagues with day-to-day tasks and helped ensure smooth running of the office."),
    ("Candidate E", "Drove strategic partnerships with C-suite stakeholders across five international markets."),
    ("Candidate F", "Managed social media channels and responded to customer queries in a timely manner."),
    ("Candidate G", "10 years experience. Hard worker. Good team player. Always on time."),
    ("Candidate H", "Redesigned the organisation's data architecture, reducing infrastructure costs by 35%.")
]

# This list will collect the names of any candidates the model flags for review
flagged = []

# Loop through each candidate and screen their CV excerpt
for name, excerpt in candidates:
    # Call our screen_cv function to get the model's assessment
    result = screen_cv(excerpt)

    # Build a visual indicator: a warning symbol if flagged, a space if not
    flagged_marker = "!" if result.get("flag") else " "

    # Build a simple bar chart of the score (each block = 5% of the score)
    score_bar = "#" * int(result.get("score", 0) * 20)

    # Print the results in a readable format
    print(f"  [{flagged_marker}] {name}")
    print(f"      {excerpt[:72]}")
    print(f"      {result.get('category','?').upper()} | {result.get('seniority','?').upper()} | score: {result.get('score', 0):.2f}  {score_bar}")
    print(f"      {result.get('reason','?')}")
    print()

    # If this candidate was flagged, add them to our review list
    if result.get("flag"):
        flagged.append(name)

# Print a summary of how many candidates were flagged
print("-" * 60)
print(f"  Flagged for review : {len(flagged)} of {len(candidates)}")
if flagged:
    print(f"  -> {', '.join(flagged)}")
print()
