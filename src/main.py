import os
import datetime
from dotenv import load_dotenv
from anthropic import Anthropic

# Load your .env file (contains ANTHROPIC_API_KEY and, optionally, ANTHROPIC_MODEL)
load_dotenv()

MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")
API_KEY = os.getenv("ANTHROPIC_API_KEY")

if not API_KEY:
    raise EnvironmentError("❌ Missing ANTHROPIC_API_KEY — set it in your .env file.")

client = Anthropic(api_key=API_KEY)

INPUT_FILE = "sample_data/meeting_notes.txt"
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def summarize(text: str) -> str:
    """Call the model to summarize meeting or project notes."""
    prompt = f"""You are a Technical Program Manager AI assistant.
Summarize the following notes into a brief weekly report with:
- Highlights
- Risks & Mitigations
- Next Steps
- Stakeholder Pulse (Eng, Product, Ops)

Notes:
{text}
"""
    with client.messages.stream(
        model=MODEL,
        max_tokens=16000,
        system="You create crisp TPM executive summaries.",
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        response = stream.get_final_message()
    if response.stop_reason == "max_tokens":
        raise RuntimeError("The reply hit the max_tokens cap and is cut off; no summary written.")
    # A reply can hold non-text blocks (such as thinking); keep only the text.
    return "".join(block.text for block in response.content if block.type == "text").strip()


def write_markdown(summary: str) -> str:
    today = datetime.date.today().strftime("%Y-%m-%d")
    filename = f"weekly_summary_{today}.md"
    out_path = os.path.join(OUTPUT_DIR, filename)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"# Weekly Summary ({today})\n\n{summary}\n")
    return out_path


def main():
    notes = read_text(INPUT_FILE)
    summary = summarize(notes)
    path = write_markdown(summary)
    print(f"✅ Wrote summary to {path}")


if __name__ == "__main__":
    main()
