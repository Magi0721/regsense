"""
RegSense — Agentic Compliance Extraction Engine
SEBI Securities Market TechSprint @ GFF 2026 | RegTech Track

Reads a SEBI circular (plain text) and extracts every compliance
obligation into a structured, auditable record.

Usage:
    export ANTHROPIC_API_KEY=your_key_here
    python extract.py sample_circular.txt
    python extract.py sample_circular.txt --diff previous_obligations.json
"""

import argparse
import json
import os
import sys

try:
    import anthropic
except ImportError:
    print("Install the SDK first: pip install anthropic")
    sys.exit(1)

MODEL = "claude-sonnet-4-6"

EXTRACTION_PROMPT = """You are a regulatory compliance analyst. Read the following SEBI circular \
text and extract EVERY distinct compliance obligation it contains.

For each obligation, return a JSON object with these fields:
- rule: short plain-English description of what must be done
- applies_to: which entity/entities this applies to
- deadline: the deadline or frequency (exact wording/timeframe from the text)
- evidence: what proof/document is required to demonstrate compliance
- source: the paragraph number or clause this was extracted from

Return ONLY a valid JSON array of these objects — no markdown fences, no preamble, no commentary.

Circular text:
\"\"\"
{circular_text}
\"\"\"
"""


def extract_obligations(circular_text: str) -> list:
    """Call the LLM to extract structured obligations from raw circular text."""
    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        messages=[{"role": "user", "content": EXTRACTION_PROMPT.format(circular_text=circular_text)}],
    )
    raw = "".join(block.text for block in response.content if block.type == "text").strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)


def diff_obligations(old: list, new: list) -> dict:
    """Compare two obligation sets and report additions, removals, and changes."""

    def key(o):
        return o["rule"].lower().strip()[:30]

    old_map = {key(o): o for o in old}
    new_map = {key(o): o for o in new}

    added = [o for k, o in new_map.items() if k not in old_map]
    removed = [o for k, o in old_map.items() if k not in new_map]
    changed = [
        {"rule": new_map[k]["rule"], "old_deadline": old_map[k]["deadline"], "new_deadline": new_map[k]["deadline"]}
        for k in new_map
        if k in old_map and old_map[k]["deadline"] != new_map[k]["deadline"]
    ]
    return {"added": added, "removed": removed, "changed": changed}


def main():
    parser = argparse.ArgumentParser(description="Extract structured compliance obligations from a SEBI circular.")
    parser.add_argument("circular_file", help="Path to a .txt file containing the circular text")
    parser.add_argument("--diff", help="Path to a previously saved obligations .json file, to detect changes")
    parser.add_argument("-o", "--output", default="obligations.json", help="Where to save extracted obligations")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY in your environment first.")
        sys.exit(1)

    with open(args.circular_file, "r", encoding="utf-8") as f:
        circular_text = f.read()

    print(f"Reading {args.circular_file} ...")
    obligations = extract_obligations(circular_text)
    print(f"Extracted {len(obligations)} obligations:\n")
    for o in obligations:
        print(f"- [{o['source']}] {o['rule']}")
        print(f"    Applies to: {o['applies_to']}")
        print(f"    Deadline:   {o['deadline']}")
        print(f"    Evidence:   {o['evidence']}\n")

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(obligations, f, indent=2)
    print(f"Saved structured obligations to {args.output}")

    if args.diff:
        with open(args.diff, "r", encoding="utf-8") as f:
            previous = json.load(f)
        result = diff_obligations(previous, obligations)
        print("\n--- Change Detection vs Previous Circular ---")
        print(f"Added:   {len(result['added'])}")
        print(f"Removed: {len(result['removed'])}")
        print(f"Changed: {len(result['changed'])}")
        for c in result["changed"]:
            print(f"  * {c['rule']}: {c['old_deadline']} -> {c['new_deadline']}")


if __name__ == "__main__":
    main()
