#!/usr/bin/env python3
"""
watson-wiki / ingest.py
Reads files from /raw, sends them to Mistral via Ollama,
and writes structured wiki pages to /wiki.
"""

import os
import subprocess
import hashlib
import json
from datetime import datetime

try:
    from pdfminer.high_level import extract_text as extract_pdf_text
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

RAW_FOLDER = "raw"
WIKI_FOLDER = "wiki"
LOG_FILE = "logs/ingestion.json"

def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    return {}

def save_log(log):
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)

def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

def ask_llm(prompt, model="mistral"):
    result = subprocess.run(
        ["ollama", "run", model],
        input=prompt.encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    return result.stdout.decode().strip()

def read_file(file_path, filename):
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        if not PDF_SUPPORT:
            print(f"  Skipping {filename} — run: pip3 install pdfminer.six")
            return None
        content = extract_pdf_text(file_path)
        if not content or not content.strip():
            print(f"  Skipping {filename} — PDF appears to be scanned/image-only")
            return None
        return content
    else:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

def process_file(file_path, filename):
    content = read_file(file_path, filename)
    if not content:
        return None

    print(f"  Processing: {filename}")

    prompt = f"""You are an AI wiki builder for a personal knowledge base called Watson Wiki.

Convert the document below into structured wiki notes in Markdown.

Rules:
- Create one or more focused wiki pages
- Each page: Title, Summary (3-5 lines), Key Concepts (bullet list), Related Topics, Source
- Link related concepts using [[concept]] notation (Obsidian style)
- Keep pages concise and reusable
- Do not copy the document verbatim — synthesize and structure it

DOCUMENT ({filename}):
{content}
"""

    output = ask_llm(prompt)

    # Save wiki page
    base_name = os.path.splitext(filename)[0]
    output_path = os.path.join(WIKI_FOLDER, f"{base_name}.md")

    with open(output_path, "w") as f:
        f.write(f"---\nsource: {filename}\ngenerated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n---\n\n")
        f.write(output)

    print(f"  Saved: {output_path}")
    return output_path

def update_index():
    pages = [f for f in os.listdir(WIKI_FOLDER) if f.endswith(".md") and f != "index.md"]
    lines = ["# Watson Wiki Index\n", f"_Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}_\n\n"]
    for page in sorted(pages):
        name = os.path.splitext(page)[0]
        lines.append(f"- [[{name}]]\n")

    with open(os.path.join(WIKI_FOLDER, "index.md"), "w") as f:
        f.writelines(lines)
    print("  Updated: wiki/index.md")

def main():
    os.makedirs(WIKI_FOLDER, exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    log = load_log()
    supported = (".txt", ".md", ".pdf")
    files = [f for f in os.listdir(RAW_FOLDER) if not f.startswith(".") and f.lower().endswith(supported)]

    if not files:
        print("No files in /raw. Drop documents there and re-run.")
        return

    processed = 0
    for filename in files:
        path = os.path.join(RAW_FOLDER, filename)
        h = file_hash(path)

        if log.get(filename) == h:
            print(f"  Skipping (unchanged): {filename}")
            continue

        process_file(path, filename)
        log[filename] = h
        processed += 1

    save_log(log)
    update_index()

    print(f"\nDone. {processed} file(s) processed.")

if __name__ == "__main__":
    main()
