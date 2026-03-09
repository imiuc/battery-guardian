# Contributing

Contributions are welcome. Please follow these guidelines.

## Getting started

```bash
git clone https://github.com/YOUR_USERNAME/battery-guardian.git
cd battery-guardian
```

## Python (desktop)

```bash
cd desktop
pip install -r requirements.txt
python battery_guardian.py --test   # verify notifications work
python battery_guardian.py          # run normally
```

Linting:
```bash
pip install flake8
flake8 battery_guardian.py --max-line-length=100
```

## Web (PWA)

```bash
cd web
python3 -m http.server 8080
# open http://localhost:8080
```

No build step. Pure HTML/CSS/JS — no frameworks, no bundler.

## Pull requests

- Keep changes focused. One feature or fix per PR.
- Match the existing code style (monospace-friendly, no unnecessary abstraction).
- Test on at least one platform before submitting.
- Update README.md if behavior changes.

## Reporting issues

Open an issue with:
- OS and browser/Python version
- Steps to reproduce
- Expected vs actual behavior
