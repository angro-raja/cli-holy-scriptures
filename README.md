# cli-holy-scriptures (`holy`)

**Simple, fast Windows CLI tool for random curated and topic-based KJV Bible verses.**

Zero clutter, instant terminal output, optional automatic daily verse every 24 hours, and one-line PowerShell install & uninstall.

---

## Install (One-Line PowerShell)

```powershell
irm https://raw.githubusercontent.com/angro-raja/cli-holy-scriptures/main/install.ps1 | iex
```

Open a new terminal window after installation.

## Uninstall (One-Line PowerShell)

```powershell
irm https://raw.githubusercontent.com/angro-raja/cli-holy-scriptures/main/uninstall.ps1 | iex
```

---

## Usage

| Command | Description |
| --- | --- |
| `holy` | Print a random curated KJV Bible verse |
| `holy /enabledaily` | Automatically show a daily verse once every 24 hours when opening the CLI |
| `holy /disabledaily` | Disable the automatic daily verse |

### Topic Filters

| Command | Theme |
| --- | --- |
| `holy -fear` | Overcoming fear |
| `holy -courage` | Courage & boldness |
| `holy -strength` | Strength & perseverance |
| `holy -peace` | Peace & calm |
| `holy -wisdom` | Wisdom & discernment |
| `holy -hope` | Hope & renewal |
| `holy -faith` | Faith & trust |
| `holy -love` | Love & compassion |
| `holy -guidance` | Guidance & direction |

## Requirements

- **Windows 10 / 11**
- **Python 3** available in `PATH`
