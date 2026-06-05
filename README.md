# ⬛ QR Code Generator

A clean, fast, free QR Code Generator built with Python Flask and Docker.
Generate QR codes for URLs, plain text, email addresses, phone numbers, WiFi credentials, and contact cards (vCard).

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED)

---

## Features

- 6 QR code types: URL, Text, Email, Phone, WiFi, Contact (vCard)
- Custom QR colour and background colour
- Square and Rounded module styles
- Three size options (Small / Medium / Large)
- Instant preview in the browser
- One-click PNG download
- Fully containerised with Docker

---

## Quick Start

### Run with Docker (recommended)

```bash
docker compose up --build
```

Open `http://localhost:5000` in your browser.

---

### Run locally (Python)

```bash
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`

---

## Project Structure

```
qr-code-generator/
├── app.py                  # Flask backend
├── templates/
│   └── index.html          # Frontend UI
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Tech Stack

| Layer     | Technology          |
|-----------|---------------------|
| Backend   | Python 3.11 + Flask |
| QR Engine | qrcode + Pillow     |
| Frontend  | HTML + CSS + JS     |
| Container | Docker              |

---

## Author

Built by [Mohit Kumar](https://github.com/x-Doc-X)
