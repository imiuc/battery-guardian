# battery-guardian

Notify when battery reaches a charge threshold. Works on every device and OS.

---

## How it works

Two independent implementations — use whichever fits your device:

| Approach | Platforms | Method |
|---|---|---|
| Python script | Windows, macOS, Linux | Native OS notifications via `psutil` + `plyer` |
| Web PWA | Android, desktop browsers | Browser Battery API + Web Notifications |

iOS has no Battery API access in browsers. On Apple devices, use macOS + the Python script.

---

## Desktop — Python

### Install

```bash
git clone https://github.com/YOUR_USERNAME/battery-guardian.git
cd battery-guardian/desktop
pip install -r requirements.txt
```

### Run

```bash
# default: alert at 95%, check every 60s
python battery_guardian.py

# custom threshold
python battery_guardian.py --threshold 80

# custom interval + re-notify interval
python battery_guardian.py --threshold 90 --interval 30 --repeat 3

# test that notifications work
python battery_guardian.py --test
```

### Options

| Flag | Default | Description |
|---|---|---|
| `--threshold` / `-t` | `95` | Battery % to trigger alert |
| `--interval` / `-i` | `60` | Seconds between polls |
| `--repeat` / `-r` | `5` | Minutes before re-alerting if still above threshold |
| `--test` | | Send test notification and exit |

### Run on startup

**Windows** — create a `.bat` file and drop it in `shell:startup`:
```bat
@echo off
pythonw "C:\path\to\battery_guardian.py" --threshold 95
```

**macOS** — create `~/Library/LaunchAgents/com.battery-guardian.plist`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>          <string>com.battery-guardian</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/python3</string>
    <string>/path/to/battery_guardian.py</string>
    <string>--threshold</string><string>95</string>
  </array>
  <key>RunAtLoad</key>      <true/>
  <key>KeepAlive</key>      <true/>
</dict>
</plist>
```
```bash
launchctl load ~/Library/LaunchAgents/com.battery-guardian.plist
```

**Linux** — create `~/.config/systemd/user/battery-guardian.service`:
```ini
[Unit]
Description=Battery Guardian
After=graphical-session.target

[Service]
ExecStart=/usr/bin/python3 /path/to/battery_guardian.py --threshold 95
Restart=always

[Install]
WantedBy=default.target
```
```bash
systemctl --user enable battery-guardian
systemctl --user start battery-guardian
```

---

## Web / PWA

No install required. Open in browser, grant notification permission, optionally install to home screen.

### Self-host

```bash
cd web
python3 -m http.server 8080
# open http://localhost:8080
```

> Notifications and service workers require HTTPS (or localhost).

### Deploy

**GitHub Pages** (free, recommended):
See publishing steps below.

**Netlify**:
```bash
# drag-and-drop the /web folder at app.netlify.com/drop
# or via CLI:
npx netlify-cli deploy --dir=web --prod
```

**Vercel**:
```bash
npx vercel web/
```

### Install as PWA (Android / desktop Chrome)

1. Open the hosted URL in Chrome
2. Tap the install banner or open browser menu → "Add to Home Screen" / "Install app"
3. Grant notification permission
4. The app now runs persistently and monitors in the background

---

## Project structure

```
battery-guardian/
├── desktop/
│   ├── battery_guardian.py     # Python monitor (Win/Mac/Linux)
│   └── requirements.txt
├── web/
│   ├── index.html              # Single-file PWA
│   ├── manifest.json           # PWA manifest
│   └── sw.js                   # Service worker
├── .github/
│   ├── workflows/ci.yml
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## License

[MIT](LICENSE)
