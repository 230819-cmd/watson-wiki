# Watson Wiki

A self-updating personal knowledge base powered by **Mistral** (via Ollama) and visualised in **Obsidian**. Drop documents in, get a living linked wiki out.

---

## Stack (100% Free)

| Tool | Role |
|------|------|
| [Ollama](https://ollama.com) | Local LLM runner |
| Mistral 7B | AI brain (fast + free) |
| Obsidian | Knowledge base UI |
| Python | Automation glue |

---

## Setup

### 1. Install Ollama
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull mistral
```

### 2. Clone this repo
```bash
git clone https://github.com/230819-cmd/watson-wiki.git
cd watson-wiki
```

### 3. Open in Obsidian
Point Obsidian to the `watson-wiki/` folder as your vault.

Enable:
- Graph view
- Backlinks
- Search

---

## Daily Workflow

```
1. Drop files into /raw      (PDF, .txt, .md, notes, links)
2. Run: python ingest.py     (AI reads + builds wiki pages)
3. Open Obsidian             (your wiki/graph appears)
4. Run: python query.py      (ask Watson questions)
```

---

## Folder Structure

```
watson-wiki/
├── raw/          # Drop your documents here
├── wiki/         # AI-generated wiki pages (Obsidian vault root)
├── templates/    # Optional page templates
├── logs/         # Ingestion tracking (skips unchanged files)
├── CLAUDE.md     # AI behaviour rules
├── ingest.py     # Ingestion engine
└── query.py      # Ask questions over your wiki
```

---

## Commands

| Command | What it does |
|---------|-------------|
| `python ingest.py` | Process new/changed files in /raw |
| `python query.py` | Chat with Watson over your wiki |

---

## Roadmap

- [ ] PDF support (via `pdfminer`)
- [ ] Duplicate detection + page merging
- [ ] Embedding search (FAISS/ChromaDB)
- [ ] Fly.io cloud deployment
- [ ] Telegram bot interface (Watson v2)
