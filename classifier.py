# =============================================================================
# classifier.py — Interactive text classifier using the Anthropic Python SDK
# =============================================================================
#
# This script shows a different way to call Claude: using the official
# Anthropic Python SDK instead of raw HTTP requests (like demo.py does).
#
# It also demonstrates "structured outputs" — a feature where you give the
# model a JSON schema and it guarantees its response matches that exact shape.
# This is useful when you need reliable, parseable data (not free-form text).
#
# The classifier sorts customer support messages into categories like
# "spam", "billing", "urgent", etc.
#
# Before running this, make sure you've:
#   1. Installed dependencies:  pip install -r requirements.txt
#   2. Created a .env file with your API key:  ANTHROPIC_API_KEY=sk-ant-...
#
# Run it with:  python classifier.py
# Then type messages and see how they get classified. Type 'quit' to exit.
# =============================================================================

import os
import json
import anthropic         # The official Anthropic Python SDK
from dotenv import load_dotenv

# Load the API key from .env (the SDK reads ANTHROPIC_API_KEY automatically)
load_dotenv()

# Create an API client. The SDK handles all the HTTP details for you —
# headers, authentication, retries, etc. Compare this to demo.py where
# we had to set all of that up manually.
client = anthropic.Anthropic()

# ---------------------------------------------------------------------------
# Define the categories and the expected JSON structure
# ---------------------------------------------------------------------------

# These are the categories the classifier can assign to a message.
# You could change these to fit any use case (e.g. email sorting, ticket routing).
CATEGORIES = ["spam", "support", "billing", "feedback", "urgent"]

# This is a "JSON Schema" — a formal description of what the model's output
# should look like. Think of it as a template:
#   {
#     "category": "billing",       (must be one of the CATEGORIES above)
#     "confidence": 0.95,          (a number from 0.0 to 1.0)
#     "reasoning": "User asks...", (a string explaining why)
#     "is_urgent": false            (true or false)
#   }
#
# When we pass this schema to the API using "output_config", Claude is
# guaranteed to return JSON that matches this exact structure.
# Without this, the model might return free text, inconsistent field names,
# or extra fields we don't expect.
CLASSIFICATION_SCHEMA = {
    "type": "object",
    "properties": {
        "category": {
            "type": "string",
            "enum": CATEGORIES,          # Must be one of our defined categories
            "description": "The primary category for this message.",
        },
        "confidence": {
            "type": "number",
            "description": "Confidence score from 0.0 to 1.0.",
        },
        "reasoning": {
            "type": "string",
            "description": "One sentence explaining the classification.",
        },
        "is_urgent": {
            "type": "boolean",
            "description": "Whether this message needs immediate attention.",
        },
    },
    "required": ["category", "confidence", "reasoning", "is_urgent"],
    "additionalProperties": False,  # Don't allow any extra fields
}


def classify(text: str) -> dict:
    """
    Classify a single text message into one of the support categories.

    This sends the text to Claude with:
      - A system prompt explaining the classification task
      - An output_config with our JSON schema (structured outputs)

    The model's response is guaranteed to be valid JSON matching our schema,
    so we can safely parse it with json.loads().
    """
    response = client.messages.create(
        model="claude-sonnet-4-6",       # Which model to use
        max_tokens=256,                  # Max response length
        # The system prompt tells Claude what role to play and what to do
        system=(
            "You are a text classifier for a customer support system. "
            f"Classify each message into one of these categories: {', '.join(CATEGORIES)}. "
            "Assess urgency based on severity and time-sensitivity."
        ),
        # output_config tells the API to enforce our JSON schema on the response.
        # This is what makes "structured outputs" work — the model can only
        # return JSON that matches this exact shape.
        output_config={
            "format": {
                "type": "json_schema",
                "schema": CLASSIFICATION_SCHEMA,
            }
        },
        # The user's message to classify
        messages=[{"role": "user", "content": text}],
    )

    # response.content[0].text is a JSON string — parse it into a dictionary
    return json.loads(response.content[0].text)


def classify_batch(messages: list[str]) -> list[dict]:
    """
    Classify multiple messages at once.
    This is a simple loop — for production use, you'd want to look into
    the Anthropic batch API for better performance.
    """
    return [classify(msg) for msg in messages]


# ---------------------------------------------------------------------------
# Interactive loop — lets you type messages and see classifications in real time
# ---------------------------------------------------------------------------
# This block only runs when you execute this file directly (python classifier.py),
# not when you import it as a module in another script.

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("  TEXT CLASSIFIER  (Anthropic API + Structured Outputs)")
    print("=" * 70)
    print(f"  Categories: {', '.join(CATEGORIES)}")
    print("  Type a message to classify it. Enter 'quit' to exit.\n")

    # Keep asking for input until the user types 'quit'
    while True:
        text = input("  > ").strip()

        # Skip empty input
        if not text:
            continue

        # Exit if the user types quit, exit, or q
        if text.lower() in ("quit", "exit", "q"):
            print("  Bye!\n")
            break

        # Classify the message and display the result
        result = classify(text)
        urgent_marker = " URGENT " if result["is_urgent"] else ""
        conf_bar = "#" * int(result["confidence"] * 10)

        print(f"\n  {'!' if result['is_urgent'] else 'o'} [{result['category'].upper()}] {urgent_marker}")
        print(f"    Confidence: {result['confidence']:.0%}  {conf_bar}")
        print(f"    Reason: {result['reasoning']}")
        print()
