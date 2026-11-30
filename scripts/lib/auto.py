"""Cards for the public repos that profile.toml doesn't list.

Every public repo you own (not forks, not archived, not this profile repo) gets
a card, unless profile.toml lists it under [[featured]] or in [auto] hide.
The card is built from what GitHub knows about the repo:

  title    the repo name with dashes as spaces: smart-finance-manager -> Smart Finance Manager
  summary  the repo's description (the About box on GitHub)
  area     AI, Security, Games or Algorithms when the name, description, topics
           or packages point there, otherwise Apps
  tech     its main languages, then well-known packages from requirements.txt
           or package.json, then topics that name a language or tool
"""
import re
import unicodedata

from .svg import regular

# Checked in order against the repo name, description and topics (whole words).
AREA_WORDS = [
    ("AI", r"ai|ml|llms?|gpt|nlp|machine learning|deep learning|neural|distil\w*|chatbots?"),
    ("Security", r"security|cyber\w*|pentest\w*|ctf|vulnerabilit\w+|malware|phishing|osint|exploits?|"
                 r"firewalls?|intrusion|threats?|forensics?"),
    ("Games", r"games?|gaming|gamedev|unity|godot|minecraft|roblox|multiplayer|pong"),
    ("Algorithms", r"algorithms?|data structures?|dsa|sorting|leetcode"),
]

# Package name (as written in requirements.txt or package.json) -> how it's shown.
PACKAGES = {
    # Python
    "flask": "Flask", "django": "Django", "fastapi": "FastAPI", "streamlit": "Streamlit", "gradio": "Gradio",
    "torch": "PyTorch", "tensorflow": "TensorFlow", "keras": "Keras", "transformers": "Transformers",
    "unsloth": "Unsloth", "ollama": "Ollama", "langchain": "LangChain", "openai": "OpenAI API",
    "scikit-learn": "scikit-learn", "xgboost": "XGBoost", "pandas": "pandas", "numpy": "NumPy",
    "opencv-python": "OpenCV", "pygame": "Pygame", "sqlalchemy": "SQLAlchemy", "pymysql": "MySQL",
    "mysql-connector-python": "MySQL", "psycopg2": "PostgreSQL", "psycopg2-binary": "PostgreSQL",
    "pymongo": "MongoDB", "selenium": "Selenium", "scrapy": "Scrapy", "scapy": "Scapy",
    "pyqt5": "PyQt", "pyqt6": "PyQt", "pyside6": "Qt", "kivy": "Kivy", "pywebview": "pywebview",
    "jinja2": "Jinja2", "dnspython": "dnspython",
    # JavaScript and TypeScript
    "react": "React", "next": "Next.js", "vue": "Vue", "svelte": "Svelte", "@angular/core": "Angular",
    "electron": "Electron", "express": "Express", "fastify": "Fastify", "socket.io": "Socket.IO",
    "ws": "WebSockets", "three": "Three.js", "phaser": "Phaser", "tailwindcss": "Tailwind CSS",
    "vite": "Vite", "mongoose": "MongoDB", "mongodb": "MongoDB", "mysql2": "MySQL", "pg": "PostgreSQL",
    "sqlite3": "SQLite", "better-sqlite3": "SQLite", "@prisma/client": "Prisma", "d3": "D3",
    "chart.js": "Chart.js", "react-native": "React Native", "discord.js": "discord.js",
}

# Topics (set in the About box on GitHub) that name a language or tool, beyond PACKAGES.
TOPICS = {
    "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", "java": "Java",
    "c": "C", "cpp": "C++", "csharp": "C#", "go": "Go", "golang": "Go", "rust": "Rust",
    "kotlin": "Kotlin", "nodejs": "Node.js", "node": "Node.js", "nextjs": "Next.js",
    "sqlite": "SQLite", "mysql": "MySQL", "postgresql": "PostgreSQL", "mongodb": "MongoDB",
    "docker": "Docker", "pytorch": "PyTorch", "opencv": "OpenCV", "tailwind": "Tailwind CSS",
    "websocket": "WebSockets", "websockets": "WebSockets", "unity": "Unity", "unity3d": "Unity",
    "godot": "Godot", "blender": "Blender", "arduino": "Arduino", "raspberry-pi": "Raspberry Pi",
}

# Packages that say which area a repo belongs to when its words don't.
PACKAGE_AREAS = {
    "torch": "AI", "tensorflow": "AI", "keras": "AI", "transformers": "AI", "unsloth": "AI",
    "ollama": "AI", "langchain": "AI", "openai": "AI", "scikit-learn": "AI", "xgboost": "AI",
    "pygame": "Games", "phaser": "Games", "scapy": "Security",
}

# Characters the card font doesn't have, swapped for ones it does.
SWAPS = {"→": "->", "←": "<-", "₹": "Rs ", "✓": "", "✔": "", "✅": ""}


def cards(cfg, cache):
    """Card entries, in the same shape as [[featured]], for every unlisted public repo."""
    settings = cfg.get("auto", {})
    if not settings.get("enabled", True):
        return []
    hidden = {h.split("/")[-1].lower() for h in settings.get("hide", [])}
    listed = {f["repo"].lower() for f in cfg.get("featured", [])}
    ignore = set(cfg.get("languages", {}).get("ignore", []))
    glyphs = set(regular().glyphs)

    out = []
    for repo in cache.get("public_owned", []):
        meta = cache.get("repos", {}).get(repo, {})
        name = repo.split("/")[1]
        if repo.lower() in listed or name.lower() in hidden or meta.get("archived"):
            continue
        langs = main_languages(cache.get("lang_bytes", {}).get(repo, {}), ignore)
        packages = cache.get("packages", {}).get(repo, {}).get("names", [])
        summary = clean(meta.get("description", ""), glyphs)
        if summary:
            summary = summary[0].upper() + summary[1:]
            if summary[-1] not in ".!?…":
                summary += "."
            tech = langs
        else:
            # no description on GitHub yet: say what it's written in, and don't repeat that below
            summary = f"Written in {' and '.join(langs[:2])}." if langs else "No description yet."
            tech = []
        topics = meta.get("topics", [])
        tech = dedupe(tech + [PACKAGES[p] for p in packages if p in PACKAGES]
                      + [TOPICS.get(t) or PACKAGES.get(t) for t in topics])[:5]
        text = " ".join([name.replace("-", " ").replace("_", " "), meta.get("description") or "", *topics])
        out.append({
            "repo": repo,
            "title": clean(title_from_name(name), glyphs),
            "summary": summary,
            "area": area_of(text) or next((PACKAGE_AREAS[p] for p in packages if p in PACKAGE_AREAS), "Apps"),
            "tech": tech,
            "wide": False,
            "auto": True,
            "_described": bool(meta.get("description")),
            "_created": meta.get("created", ""),
        })
    # repos with a description first, newest first within each group
    out.sort(key=lambda c: c["_created"], reverse=True)
    out.sort(key=lambda c: not c["_described"])
    return out


def title_from_name(name):
    """smart-finance-manager -> Smart Finance Manager; keeps names like CyberTool as they are."""
    words = [w for w in re.split(r"[-_\s]+", name) if w]
    return " ".join(w[:1].upper() + w[1:] if w.islower() else w for w in words)


def area_of(text):
    low = text.lower()
    for area, words in AREA_WORDS:
        if re.search(rf"\b(?:{words})\b", low):
            return area
    return None


def main_languages(lang_bytes, ignore):
    """Languages making up at least 10% of the code, biggest first (at most 3)."""
    kept = {k: v for k, v in lang_bytes.items() if k not in ignore} or dict(lang_bytes)
    total = sum(kept.values()) or 1
    ranked = sorted(kept.items(), key=lambda kv: -kv[1])
    return [k for k, v in ranked if v / total >= 0.10][:3]


def clean(text, glyphs):
    """Plain text the card font can draw: no emoji or :emoji: codes, single spaces."""
    text = unicodedata.normalize("NFKC", text or "")
    text = re.sub(r":[a-z0-9_+-]+:", "", text)
    for bad, good in SWAPS.items():
        text = text.replace(bad, good)
    text = "".join(ch for ch in text if ch in glyphs or ch.isspace())
    return " ".join(text.split())


def dedupe(items):
    seen, out = set(), []
    for it in items:
        if it and it.lower() not in seen:
            seen.add(it.lower())
            out.append(it)
    return out
