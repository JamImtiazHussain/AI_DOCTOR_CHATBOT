# AI Doctor Chatbot

A conversational AI chatbot that helps users identify possible medical conditions based on their symptoms. Supports both English and Roman Urdu input. Built with Python, Streamlit, and Groq AI.

---

## Features

- Chat-style interface (WhatsApp-like)
- Symptom input in English or Roman Urdu
- Keyword-based disease matching (14 diseases)
- AI-generated friendly responses via Groq API
- Severity badges (Low / Medium / High risk)
- Language toggle: English / Roman Urdu responses
- Quick example buttons for fast testing
- Fully offline fallback if no API key is set

---

## Project Structure

```
ai-doctor-chatbot/
├── app.py            # Main Streamlit application
├── data.csv          # Disease dataset (14 conditions)
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

---

## Setup Instructions

### Step 1 — Prerequisites

Make sure you have **Python 3.9+** installed. You can check with:

```bash
python --version
```

### Step 2 — Clone or Download the Project

Place all files (`app.py`, `data.csv`, `requirements.txt`) in the same folder.

### Step 3 — Install Dependencies

Open a terminal in the project folder and run:

```bash
pip install -r requirements.txt
```

### Step 4 — (Optional) Add Groq API Key

For AI-generated responses, get a free API key from [https://console.groq.com](https://console.groq.com).

Then open `app.py` and replace the placeholder on line 13:

```python
GROQ_API_KEY = "YOUR_GROQ_API_KEY_HERE"
```

with your actual key:

```python
GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxxx"
```

> Without an API key the app still works — it uses built-in template responses.

### Step 5 — Run the App

```bash
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`.

---

## How to Use

1. Type your symptoms in the chat box (e.g., *"I have fever and headache"* or *"Mujhe bukhar hai"*)
2. Press **Send** or use the quick example buttons
3. The bot responds with:
   - Likely disease name
   - Brief description
   - Precautions / advice
   - Risk badge (Low / Medium / High)
4. Switch language using the **sidebar toggle** (English / Roman Urdu)

---

## Supported Diseases

| Disease | Severity |
|---|---|
| Fever | Medium |
| Common Cold | Low |
| Influenza (Flu) | Medium |
| Malaria | High |
| Dengue | High |
| Typhoid | High |
| Gastroenteritis | Medium |
| Headache | Low |
| Hypertension | High |
| Diabetes | High |
| Asthma | Medium |
| Chickenpox | Medium |
| Conjunctivitis | Low |
| UTI | Medium |

---

## Disclaimer

This chatbot is for **informational and educational purposes only**. It does not replace professional medical advice. Always consult a qualified healthcare provider for diagnosis and treatment.

---

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Language | Python 3.9+ |
| Dataset | CSV (Pandas) |
| AI Model | Groq LLaMA3-8b |
| Matching | Keyword-based |
