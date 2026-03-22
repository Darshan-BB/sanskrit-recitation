# Chanda–Melodic Constrained Sanskrit Recitation (Proof of Concept)

A hackathon-ready full-stack website demonstrating computational Sanskrit recitation with two constraints:
1. **Metrical framework (rhythm)**
2. **Melodic framework (pitch movement)**

This is a **Proof of Concept** focused on demonstrating technical feasibility, not complete traditional chanting accuracy.

---

## Features

- Sanskrit verse input via textarea
- Optional `.txt` file upload
- Unicode-safe Sanskrit processing
- Rule-based syllable-like tokenization
- Simple laghu/guru estimation
- Two demo metrical frameworks
- Two demo melodic frameworks
- WAV chant synthesis using sine waves + pauses
- Result page with analysis + audio player + download
- Additional pages: About, How it Works, Limitations

---

## Tech Stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python Flask
- **Audio Generation:** NumPy + built-in `wave` module (SciPy included in requirements for extensibility)

---

## Project Structure

```text
sanskrit_recitation_web/
│
├── app.py
├── text_processing.py
├── rhythm.py
├── melody.py
├── audio_gen.py
├── utils.py
├── requirements.txt
├── README.md
├── sample_verse.txt
│
├── templates/
│   ├── index.html
│   ├── result.html
│   ├── about.html
│   ├── how_it_works.html
│   └── limitations.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── generated/
```

---

## How the PoC Works

1. User inputs or uploads a Sanskrit verse.
2. `text_processing.py` splits verse into syllable-like units.
3. Laghu/Guru pattern is estimated using simple heuristics.
4. `rhythm.py` maps syllables to durations based on selected meter.
5. `melody.py` maps syllables to frequencies based on selected melody.
6. `audio_gen.py` synthesizes a chant-like WAV signal.
7. Audio is saved to `static/generated/` and shown in result page.

---

## Meter and Melody Frameworks Included

### Meters
- **Anushtubh (Demo 8-beat cycle)**
- **Tristubh-like (Demo 11-beat cycle)**

### Melodies
- **Ascending-Descending Arc**
- **Flat Chant**

---

## Setup and Run

### 1) Create and activate virtual environment (recommended)

#### Windows (PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

#### Linux/macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) Run the app
```bash
python app.py
```

### 4) Open in browser
```text
http://127.0.0.1:5000
```

---

## Sample Test Input

Use the default sample already prefilled or paste:

```text
वक्रतुण्ड महाकाय सूर्यकोटि समप्रभ ।
निर्विघ्नं कुरु मे देव सर्वकार्येषु सर्वदा ॥
```

---

## Validation and Error Handling Included

- Rejects unsupported uploads (only `.txt`)
- Handles missing input text/file
- Unicode-safe file reading with fallback decode behavior
- Prevents synthesis when no syllables detected

---

## Limitations

- Simplified rule-based syllable parser (not full Sanskrit phonology)
- Approximate laghu/guru rules
- Demo meter/melody constraints only
- Synthetic sine-wave chanting (not natural voice synthesis)
- Does not model full traditional chanting schools or advanced sandhi handling

---

## Future Work

- More accurate akshara segmentation and prosody engine
- Expanded meter libraries and validation against canonical patterns
- Better melodic grammars and region/style-specific chanting contours
- Neural vocoder or TTS layer for more natural voice quality
- Batch processing and verse-level analytics dashboard

---

## Hackathon Note

This project is intentionally modular and easy to demo:
- clear backend separation (`text_processing`, `rhythm`, `melody`, `audio_gen`)
- clean Flask route flow
- readable frontend pages for explanation and judging
