# AI Demo — Calling the Claude API with Python

This project contains two beginner-friendly Python scripts that show how to call the Claude AI API. No frameworks, no complex setup — just Python sending requests and getting responses.

## What's in here?

| File | What it does | How it calls the API |
|---|---|---|
| `demo.py` | Sends a question to Claude, then screens 8 fictional CVs and scores them | Raw HTTP requests using the `requests` library |
| `classifier.py` | Interactive text classifier — type a message, get it sorted into a category | Official Anthropic Python SDK with structured outputs |

### demo.py — Raw HTTP requests + CV screening

**Part A** sends a single question ("What is an API?") to Claude using a raw HTTP POST request. This is what every AI product does under the hood — it's just JSON in, JSON out.

**Part B** wraps the same kind of request into a function that screens CV excerpts. It sends a line from a candidate's CV and gets back a structured JSON assessment: category, seniority level, score, and whether the excerpt needs human review. This is essentially how real hiring tools work.

### classifier.py — Anthropic SDK + Structured Outputs

This script uses the official Anthropic Python SDK (instead of raw HTTP) and demonstrates **structured outputs** — you give the model a JSON schema and it guarantees its response matches that exact shape. It classifies customer support messages into categories like "spam", "billing", "urgent", etc.

Run it and type messages to see how they get classified in real time.

## Getting started from scratch

If you've never written code before, don't worry — follow these steps in order and you'll be up and running in about 10 minutes.

### 1. Download a code editor (IDE)

You need a code editor to open and edit the files. Download one of these (both are free):

- **[VS Code](https://code.visualstudio.com/)** — the most popular editor. Lightweight, lots of extensions, great for beginners.
- **[Cursor](https://www.cursor.com/)** — based on VS Code but has built-in AI features. Good if you want AI assistance while coding.

Download the one you prefer, open the installer, and follow the prompts. Both work on Mac, Windows, and Linux.

### 2. Download the project files

If the files have been shared with you as a `.zip`:

1. Download the `.zip` file
2. Unzip it (double-click on Mac, or right-click > "Extract All" on Windows)
3. Remember where you saved the unzipped folder

If the files are on GitHub:

1. Go to the repository page
2. Click the green **Code** button
3. Click **Download ZIP**
4. Unzip the downloaded file

> You're also welcome to clone the repo using SSH/Git if you're comfortable with that, but it's a bit more advanced and not required for this demo.

### 3. Open the project in your editor

1. Open VS Code (or Cursor)
2. Go to **File > Open Folder...** (on Mac: **File > Open...**)
3. Navigate to the unzipped `AI-Demo` folder and select it
4. Click **Open**

You should now see all the project files (`demo.py`, `classifier.py`, etc.) in the sidebar on the left.

### 4. Open the terminal inside your editor

You'll need a terminal to run commands. Instead of using a separate app, you can open one right inside your editor:

- **VS Code / Cursor**: Go to **Terminal > New Terminal** from the menu bar (or press `` Ctrl+` `` on Windows / `` Cmd+` `` on Mac)

A terminal panel will appear at the bottom of the window. It will already be pointed at your project folder, so you're ready to go.

## Setup

### 1. Install Python

You need Python 3.8 or later. Check if you have it:

```bash
python3 --version
```

If not, download it from [python.org](https://www.python.org/downloads/).

### 2. Clone or download this folder

Put all the files in a folder on your computer. Open a terminal and navigate to that folder:

```bash
cd path/to/AI-Demo
```

### 3. (Recommended) Create a virtual environment

A virtual environment keeps this project's packages separate from your system Python. This avoids conflicts with other projects.

```bash
# Create the virtual environment
python3 -m venv venv

# Activate it
# On Mac/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

You'll see `(venv)` in your terminal prompt when it's active.

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

This installs three packages:
- `anthropic` — the official Anthropic Python SDK
- `requests` — for making HTTP requests
- `python-dotenv` — for loading your API key from a `.env` file

### 5. Set up your API key

You need an Anthropic API key. Here's how to get one:

1. Go to [console.anthropic.com](https://console.anthropic.com/)
2. Sign up or log in
3. Go to **API Keys** and create a new key
4. Copy the key (it starts with `sk-ant-...`)

Create a file called `.env` in the project folder (note the dot at the start):

```
ANTHROPIC_API_KEY=sk-ant-paste-your-key-here
```

**Important:** Never share your API key or commit it to Git. The `.gitignore` file in this project is set up to prevent that.

### 6. Run the scripts

```bash
# Run the demo (raw HTTP + CV screening)
python demo.py

# Run the interactive classifier
python classifier.py
```

## How much does it cost?

The API charges per token (roughly 4 characters = 1 token). For these demos, each run costs a few pence at most. Check [Anthropic's pricing page](https://www.anthropic.com/pricing) for current rates.

## Key concepts

### What is an API?

An API (Application Programming Interface) is a way for two programs to talk to each other. In this case, your Python script sends a request to Anthropic's servers, and they send back Claude's response. It's like ordering food at a restaurant — you send your order (the request), the kitchen makes it (the model processes it), and the waiter brings it back (the response).

### Raw HTTP vs SDK

There are two ways to call the API, and this project shows both:

- **Raw HTTP** (`demo.py`): You build the request manually — set the URL, headers, and JSON body, then send it with `requests.post()`. More verbose, but you can see exactly what's happening.
- **SDK** (`classifier.py`): The `anthropic` library handles the HTTP details for you. Cleaner code, automatic retries, and type hints. This is what you'd use in a real project.

### System prompts vs user messages

Every API call has two types of messages:

- **System prompt**: Instructions that tell Claude how to behave (e.g., "You are a CV screening tool, return JSON"). The user doesn't see this.
- **User message**: The actual input to process (e.g., the CV excerpt or the support message).

### Structured outputs

In `classifier.py`, we pass a JSON schema to the API. This tells Claude exactly what shape its response should be — which fields, what types, what values are allowed. The model is then guaranteed to return valid JSON matching that schema. This is critical for building reliable applications where you need to parse the response programmatically.

### Tokens

Tokens are how the API measures input and output length. One token is roughly 4 characters or three-quarters of a word. You pay for both input tokens (what you send) and output tokens (what the model returns). The `max_tokens` parameter caps how long the response can be.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'requests'` | Run `pip install -r requirements.txt` (make sure your venv is activated) |
| `401 Unauthorized` or `authentication_error` | Check your API key in `.env` is correct and has no extra spaces |
| `429 Too Many Requests` | You've hit the rate limit — wait a minute and try again |
| `.env file not found` or key is `None` | Make sure `.env` is in the same folder as the scripts, and the file is named exactly `.env` |
| `JSONDecodeError` | The model returned text instead of JSON — try running again (this is rare) |

## Project structure

```
AI-Demo/
    .env               # Your API key (DO NOT share this)
    .gitignore          # Prevents .env and venv from being committed
    requirements.txt    # Python package dependencies
    demo.py             # Part A: raw HTTP request, Part B: CV screening
    classifier.py       # Interactive classifier with structured outputs
    README.md           # This file
```
