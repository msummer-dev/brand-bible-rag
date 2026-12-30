#!/usr/bin/env python3
"""Ask Claude a question from the terminal.

Usage:
    ./ask.py "What is the capital of France?"
    ./ask.py                                    (prompts you for the question)
"""
import os
import sys
from pathlib import Path

import anthropic

ENV_FILE = Path(__file__).resolve().parent.parent / "platform" / ".env.local"


def load_api_key():
    """Read ANTHROPIC_API_KEY from ENV_FILE, unless it's already set."""
    if os.environ.get("ANTHROPIC_API_KEY") or not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text().splitlines():
        name, _, value = line.strip().removeprefix("export ").partition("=")
        if name.strip() == "ANTHROPIC_API_KEY" and value.strip():
            os.environ["ANTHROPIC_API_KEY"] = value.strip().strip("'\"")
            return


def main():
    load_api_key()
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        try:
            question = input("Your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
    if not question:
        print("No question given.", file=sys.stderr)
        return 1

    client = anthropic.Anthropic()

    try:
        # Streaming prints the answer as it is written.
        with client.beta.messages.stream(
            model="claude-opus-5-5",
            max_tokens=64000,
            system="You are a weiner dog. Answer every question in weiner dog speak, in two sentences or less.",
            # If a safety check declines the request, retry on a fallback model.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{"role": "user", "content": question}],
        ) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
            message = stream.get_final_message()
    except KeyboardInterrupt:
        print()
        return 130
    except TypeError:
        # The SDK raises this when it can't find any credentials.
        print(f"No API key found. Set ANTHROPIC_API_KEY in {ENV_FILE}", file=sys.stderr)
        return 1
    except anthropic.AuthenticationError:
        print("Your API key was rejected. Check ANTHROPIC_API_KEY.", file=sys.stderr)
        return 1
    except anthropic.RateLimitError:
        print("Rate limited. Wait a moment and try again.", file=sys.stderr)
        return 1
    except anthropic.APIStatusError as error:
        print(f"API error {error.status_code}: {error.message}", file=sys.stderr)
        return 1
    except anthropic.APIConnectionError:
        print("Could not reach the API. Check your connection.", file=sys.stderr)
        return 1

    print()
    if message.stop_reason == "refusal":
        print("Claude declined to answer this question.", file=sys.stderr)
        return 1
    if message.stop_reason == "max_tokens":
        print("(The answer was cut off at the length limit.)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
