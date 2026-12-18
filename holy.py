import json
import os
import random
import sys
import urllib.request

BASE_DIR = os.path.join(
    os.environ.get("LOCALAPPDATA") or os.path.dirname(os.path.abspath(__file__)),
    "holy",
)
BIBLE_PATH = os.path.join(BASE_DIR, "kjv.json")

URLS = [
    "https://raw.githubusercontent.com/thiagobodruk/bible/master/json/en_kjv.json",
    "https://raw.githubusercontent.com/aruljohn/Bible-kjv/master/kjv.json",
]

TOPICS = {
    "fear": [
        "Psalm 23:4", "Psalm 27:1", "Psalm 46:1", "Psalm 91:1",
        "Isaiah 41:10", "2 Timothy 1:7", "1 John 4:4",
    ],
    "courage": [
        "Joshua 1:9", "Psalm 27:1", "1 Corinthians 16:13",
        "Ephesians 6:10", "2 Timothy 1:7",
    ],
    "strength": [
        "Psalm 46:1", "Isaiah 40:31", "Isaiah 41:10",
        "Philippians 4:13", "Ephesians 6:10",
    ],
    "peace": [
        "Psalm 23:1", "John 14:27", "John 16:33",
        "Philippians 4:7", "Romans 15:13",
    ],
    "wisdom": [
        "Proverbs 3:5", "Proverbs 3:6", "Proverbs 16:3",
        "James 1:5", "Psalm 119:105",
    ],
    "hope": [
        "Jeremiah 29:11", "Romans 8:28", "Romans 15:13",
        "Lamentations 3:22", "Hebrews 11:1",
    ],
    "faith": [
        "Hebrews 11:1", "2 Corinthians 5:7", "Romans 8:28",
        "Proverbs 3:5", "Ephesians 2:8",
    ],
    "love": [
        "1 Corinthians 13:4", "1 Corinthians 16:14", "1 John 4:19",
        "Romans 8:37", "John 15:12",
    ],
    "guidance": [
        "Proverbs 3:6", "Proverbs 16:9", "Psalm 119:105",
        "Psalm 121:1", "Isaiah 40:31",
    ],
}

CURATED = sorted({ref for refs in TOPICS.values() for ref in refs})


def ensure_bible() -> str:
    if os.path.isfile(BIBLE_PATH) and os.path.getsize(BIBLE_PATH) > 100_000:
        return BIBLE_PATH

    os.makedirs(BASE_DIR, exist_ok=True)
    last_err = None
    for url in URLS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "cmd-bible/1.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = resp.read()
            json.loads(data.decode("utf-8-sig"))
            tmp = BIBLE_PATH + ".tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, BIBLE_PATH)
            return BIBLE_PATH
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Could not download KJV JSON ({last_err})")


def load_bible_map() -> dict[str, str]:
    with open(ensure_bible(), "r", encoding="utf-8-sig") as f:
        raw = json.load(f)

    verses: dict[str, str] = {}
    if isinstance(raw, list):
        for book in raw:
            if not isinstance(book, dict):
                continue
            name = book.get("name") or book.get("book") or "Book"
            for c_idx, ch in enumerate(book.get("chapters") or [], start=1):
                if isinstance(ch, list):
                    for v_idx, txt in enumerate(ch, start=1):
                        if isinstance(txt, str) and txt.strip():
                            verses[f"{name} {c_idx}:{v_idx}".lower()] = (
                                f"{name} {c_idx}:{v_idx}",
                                txt.strip(),
                            )
                elif isinstance(ch, dict):
                    c_num = ch.get("chapter", c_idx)
                    for v in ch.get("verses") or []:
                        txt = (v.get("text") or "").strip()
                        if txt:
                            ref = f"{name} {c_num}:{v.get('verse', '')}"
                            verses[ref.lower()] = (ref, txt)
    return verses


def main() -> int:
    arg = (sys.argv[1] if len(sys.argv) > 1 else "").strip().lower()
    topic = arg[1:] if arg.startswith("-") else ""

    if arg and not topic:
        print("Usage: holy [-fear|-courage|-strength|-peace|-wisdom|-hope|-faith|-love|-guidance]")
        return 1

    try:
        bible = load_bible_map()
    except Exception as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1

    pool_refs = TOPICS.get(topic) if topic else CURATED
    if topic and not pool_refs:
        print(f"Unknown topic: {arg}")
        print("Topics: " + ", ".join(f"-{k}" for k in TOPICS))
        return 1

    available = [bible[r.lower()] for r in pool_refs if r.lower() in bible]
    if not available:
        available = list(bible.values())

    ref, text = random.choice(available)
    print(f"{ref} — {text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())