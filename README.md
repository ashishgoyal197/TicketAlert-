# RCB Ticket Monitor

A headless browser script that watches the [Royal Challengers Bengaluru ticket page](https://shop.royalchallengers.com/ticket) and alerts you the moment tickets go live.

---

## How It Works

1. Launches a headless Chromium browser using **Playwright**.
2. Navigates to the ticket URL every **30 seconds**, waiting for all JavaScript to fully render (`networkidle`).
3. Every check opens a **fresh browser page** with `no-cache` headers so there is zero risk of reading a stale cached state.
4. Searches the rendered page for the string `"Tickets not available."`.
   - **Found** → prints a single overwriting status line and waits 30 s.
   - **Not found** → triggers a loud terminal bell (×5) and prints a large green alert banner.
5. Exits cleanly on `Ctrl+C`.

---

## Project Structure

```
Alert/
├── monitor.py      # Main monitoring script
├── start.cmd       # One-click launcher (Windows)
├── .gitignore
└── README.md
```

---

## Prerequisites

- **Python 3.10+** installed and on your `PATH`
- **pip** (comes with Python)
- Internet connection (for the initial Playwright browser download)

---

## Setup (first time only)

### 1. Create a virtual environment

```cmd
cd c:\code\Alert
python -m venv .venv
```

### 2. Activate the virtual environment

**Command Prompt / start.cmd (automatic):**
```cmd
.venv\Scripts\activate.bat
```

**PowerShell:**
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.venv\Scripts\Activate.ps1
```

### 3. Install Playwright

```cmd
pip install playwright
```

### 4. Download Chromium browser binary

```cmd
python -m playwright install chromium
```

> This downloads ~300 MB of browser binaries to `%LOCALAPPDATA%\ms-playwright\`. It only needs to be done once.

---

## Running the Monitor

### Option A — Double-click (easiest)

Double-click **`start.cmd`**. It activates the venv and starts the full monitor automatically.

### Option B — Terminal (full control)

**Activate the venv first (once per session):**

```cmd
.venv\Scripts\activate.bat
```

**Full monitor loop (runs until tickets go live or Ctrl+C):**

```cmd
python monitor.py
```

**One-shot test (verify everything is working, no 30 s wait):**

```cmd
python monitor.py --test
```

---

## What You Will See

### While waiting (tickets not available)
A single overwriting line updates in place:
```
[14:32:01] Still waiting — "Tickets not available." is present. Next check in 30s...
```

### When tickets go live
The terminal bell rings 5 times and a green banner prints:
```
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   ██████████   TICKETS MAY BE LIVE!   ██████████            ║
║                                                              ║
║   The phrase "Tickets not available." is GONE.              ║
║   >>> Open the site NOW: https://shop.royalchallengers.com/ticket  ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
```

### On page load timeout
```
[14:32:01] Page load timed out — retrying in 30s...
```
The script keeps running and retries automatically.

### Stopping the monitor
Press `Ctrl+C` at any time:
```
Monitor stopped by user.
```

---

## Configuration

Open `monitor.py` and edit these constants near the top:

| Constant | Default | Description |
|---|---|---|
| `URL` | RCB ticket page | URL to monitor |
| `WAIT_STRING` | `"Tickets not available."` | Exact string that signals no tickets yet |
| `POLL_INTERVAL` | `30` | Seconds between checks |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `playwright` not found | Make sure the venv is activated and you ran `pip install playwright` |
| Chromium not found | Run `python -m playwright install chromium` |
| PowerShell won't activate venv | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` first |
| No bell sound | Check your system volume; some terminals suppress `\a` — use a terminal like Windows Terminal or cmd |
| Page always times out | Your network may be slow — increase `timeout=60_000` in `check_tickets()` |
