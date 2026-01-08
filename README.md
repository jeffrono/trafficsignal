# NYC Traffic Signal Timing Review Automation

Automate submitting traffic signal timing review requests to the NYC Department of Transportation via their contact form.

## Overview

The NYC 311 portal directs traffic signal timing review requests to the DOT contact form. This tool automates filling out that form using browser automation (Playwright).

## Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install browser
playwright install chromium
```

## Usage

### Dry Run (Test without submitting)

```bash
python submit_timing_review.py \
  --cross-street-1 "Broadway" \
  --cross-street-2 "WEST 42" \
  --borough "Manhattan" \
  --description "Light cycles too short for pedestrians" \
  --name "Your Name" \
  --email "your@email.com" \
  --headed \
  --dry-run
```

### Actual Submission

Remove `--dry-run` to submit. The script will pause for you to solve the CAPTCHA manually, then auto-submit.

```bash
python submit_timing_review.py \
  --cross-street-1 "Broadway" \
  --cross-street-2 "WEST 42" \
  --borough "Manhattan" \
  --description "Light cycles too short for pedestrians" \
  --name "Your Name" \
  --email "your@email.com" \
  --headed
```

### Options

| Option | Required | Description |
|--------|----------|-------------|
| `--cross-street-1` | Yes | First street of the intersection |
| `--cross-street-2` | Yes | Second street of the intersection |
| `--borough` | Yes | Manhattan, Brooklyn, Queens, Bronx, or Staten Island |
| `--description` | No | Additional details about the timing issue |
| `--name` | No | Your name (for follow-up) |
| `--email` | No | Your email (for follow-up) |
| `--phone` | No | Your phone number |
| `--anonymous` | No | Submit without contact info |
| `--headed` | No | Show the browser window |
| `--slow-mo N` | No | Slow down actions by N milliseconds |
| `--dry-run` | No | Fill form but don't submit |

### Street Name Tips

For best results with the NYC street database:

- **Numbered streets**: Use direction prefix: `WEST 42`, `EAST 86`, `NORTH 7`
- **Named streets**: Use common names: `Broadway`, `Lexington`, `Queens Blvd`
- **Avenues**: Full or partial names work: `Flatbush`, `Atlantic`

## Other Scripts

- `record_demo.py` - Record a video demo of the form filling process
- `test_variations.py` - Run automated tests with various inputs

## How It Works

1. Navigates to the DOT contact form
2. Selects "Signals" as the topic
3. Accepts the disclaimer modal
4. Fills in location (borough, intersection)
5. Enters description and contact info
6. Pauses for manual CAPTCHA solving
7. Submits the form

## Requirements

- Python 3.10+
- Playwright
- Chromium browser (installed via Playwright)

## License

MIT
