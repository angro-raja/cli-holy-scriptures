import json
import os
import random
import sys
import time
import urllib.request
import winreg

BASE_DIR = os.path.join(
    os.environ.get("LOCALAPPDATA") or os.path.dirname(os.path.abspath(__file__)),
    "holy",
)
BIBLE_PATH = os.path.join(BASE_DIR, "kjv.json")
DAILY_STAMP_PATH = os.path.join(BASE_DIR, "last_daily.txt")
BAT_PATH = os.path.join(BASE_DIR, "holy.bat")
AUTORUN_KEY = r"Software\Microsoft\Command Processor"
AUTORUN_CMD = f'"{BAT_PATH}" --daily'
SECONDS_24H = 24 * 60 * 60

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
            req = urllib.request.Request(url, headers={"User-Agent": "cli-holy-scripture-generator/1.0"})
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


def load_bible_map() -> dict[str, tuple[str, str]]:
    with open(ensure_bible(), "r", encoding="utf-8-sig") as f:
        raw = json.load(f)

    verses: dict[str, tuple[str, str]] = {}
    if isinstance(raw, list):
        for book in raw:
            if not isinstance(book, dict):
                continue
            name = book.get("name") or book.get("book") or "Book"
            for c_idx, ch in enumerate(book.get("chapters") or [], start=1):
                if isinstance(ch, list):
                    for v_idx, txt in enumerate(ch, start=1):
                        if isinstance(txt, str) and txt.strip():
                            ref = f"{name} {c_idx}:{v_idx}"
                            verses[ref.lower()] = (ref, txt.strip())
                elif isinstance(ch, dict):
                    c_num = ch.get("chapter", c_idx)
                    for v in ch.get("verses") or []:
                        txt = (v.get("text") or "").strip()
                        if txt:
                            ref = f"{name} {c_num}:{v.get('verse', '')}"
                            verses[ref.lower()] = (ref, txt)
    return verses


def read_autorun() -> str:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, AUTORUN_KEY, 0, winreg.KEY_READ) as key:
            val, _ = winreg.QueryValueEx(key, "AutoRun")
            return str(val or "")
    except FileNotFoundError:
        return ""


def write_autorun(value: str) -> None:
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, AUTORUN_KEY) as key:
        if value.strip():
            winreg.SetValueEx(key, "AutoRun", 0, winreg.REG_SZ, value.strip())
        else:
            try:
                winreg.DeleteValue(key, "AutoRun")
            except FileNotFoundError:
                pass


def enable_daily() -> None:
    current = read_autorun()
    parts = [p.strip() for p in current.split("&") if p.strip()]
    if not any("holy.bat" in p.lower() and "--daily" in p.lower() for p in parts):
        parts.append(AUTORUN_CMD)
    write_autorun(" & ".join(parts))
    print("Daily verse enabled (shows once every 24h when opening CLI).")


def disable_daily() -> None:
    current = read_autorun()
    parts = [
        p.strip()
        for p in current.split("&")
        if p.strip() and not ("holy.bat" in p.lower() and "--daily" in p.lower())
    ]
    write_autorun(" & ".join(parts))
    print("Daily verse disabled.")


def should_run_daily() -> bool:
    try:
        with open(DAILY_STAMP_PATH, "r", encoding="utf-8") as f:
            last_ts = float(f.read().strip())
        return (time.time() - last_ts) >= SECONDS_24H
    except Exception:
        return True


def mark_daily_shown() -> None:
    os.makedirs(BASE_DIR, exist_ok=True)
    with open(DAILY_STAMP_PATH, "w", encoding="utf-8") as f:
        f.write(str(time.time()))


def main() -> int:
    arg = (sys.argv[1] if len(sys.argv) > 1 else "").strip().lower()

    if arg == "/enabledaily":
        enable_daily()
        return 0
    if arg == "/disabledaily":
        disable_daily()
        return 0
    if arg == "--daily":
        if not should_run_daily():
            return 0
        mark_daily_shown()
        arg = ""

    topic = arg[1:] if arg.startswith("-") else ""
    if arg and not topic:
        print("Usage: holy [-fear|-courage|-strength|-peace|-wisdom|-hope|-faith|-love|-guidance|/enabledaily|/disabledaily]")
        return 1

    try:
        bible = load_bible_map()
    except Exception as exc:
        if "--daily" not in sys.argv:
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