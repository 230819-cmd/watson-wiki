#!/usr/bin/env python3
"""
watson-wiki / query.py
Loads all wiki pages and lets you ask questions over them using Mistral via Ollama.
Lightweight RAG — no vector DB needed.
"""

import os
import subprocess

WIKI_FOLDER = "wiki"

def load_wiki():
    pages = {}
    for filename in os.listdir(WIKI_FOLDER):
        if filename.endswith(".md") and filename != "index.md":
            path = os.path.join(WIKI_FOLDER, filename)
            with open(path, "r", encoding="utf-8") as f:
                pages[filename] = f.read()
    return pages

def build_context(pages):
    chunks = []
    for name, content in pages.items():
        chunks.append(f"### [{name}]\n{content}\n")
    return "\n".join(chunks)

def ask_llm(prompt, model="mistral"):
    result = subprocess.run(
        ["ollama", "run", model],
        input=prompt.encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    return result.stdout.decode().strip()

def ask(question, context):
    prompt = f"""You are Watson, a personal research assistant.

You have access to a structured knowledge base. Use it to answer the question below.
Be concise and direct. Reference page names where relevant.

--- KNOWLEDGE BASE ---
{context}
--- END ---

Question: {question}
"""
    return ask_llm(prompt)

def main():
    print("Loading Watson Wiki...")
    pages = load_wiki()

    if not pages:
        print("Wiki is empty. Run ingest.py first.")
        return

    context = build_context(pages)
    print(f"{len(pages)} pages loaded. Ask Watson anything.\n")

    while True:
        try:
            q = input("You: ").strip()
            if not q:
                continue
            if q.lower() in ("exit", "quit", "bye"):
                print("Watson out.")
                break
            print("\nWatson:", ask(q, context), "\n")
        except KeyboardInterrupt:
            print("\nWatson out.")
            break

if __name__ == "__main__":
    main()
