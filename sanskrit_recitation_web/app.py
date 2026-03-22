from pathlib import Path
from uuid import uuid4

from flask import Flask, flash, redirect, render_template, request, url_for

from audio_gen import synthesize_chant
from melody import MELODY_PATTERNS, get_frequency_sequence
from rhythm import METER_PATTERNS, apply_meter_durations
from text_processing import analyze_verse
from utils import allowed_file, ensure_generated_dir, load_default_sample_verse, read_uploaded_text


BASE_DIR = Path(__file__).resolve().parent
GENERATED_DIR = BASE_DIR / "static" / "generated"

app = Flask(__name__)
app.secret_key = "hackathon-demo-secret-key"


def _extract_verse_text() -> str:
    """Collect verse text from textarea or uploaded file."""
    verse_text = (request.form.get("verse_text") or "").strip()
    uploaded_file = request.files.get("verse_file")

    if uploaded_file and uploaded_file.filename:
        if not allowed_file(uploaded_file.filename):
            raise ValueError("Please upload a valid .txt file.")
        verse_text = read_uploaded_text(uploaded_file).strip()

    return verse_text


@app.route("/", methods=["GET"])
def index():
    return render_template(
        "index.html",
        meters=list(METER_PATTERNS.keys()),
        melodies=list(MELODY_PATTERNS.keys()),
        default_meter="Anushtubh (Demo 8-beat cycle)",
        default_melody="Ascending-Descending Arc",
        sample_verse=load_default_sample_verse(BASE_DIR / "sample_verse.txt"),
    )


@app.route("/generate", methods=["POST"])
def generate():
    try:
        verse_text = _extract_verse_text()
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("index"))

    selected_meter = request.form.get("meter") or "Anushtubh (Demo 8-beat cycle)"
    selected_melody = request.form.get("melody") or "Ascending-Descending Arc"

    if not verse_text:
        flash("Please enter a Sanskrit verse or upload a .txt file.", "error")
        return redirect(url_for("index"))

    # Step 1: text analysis
    analysis = analyze_verse(verse_text)
    syllables = analysis["syllables"]

    if not syllables:
        flash("Could not detect syllables. Please provide clearer Sanskrit input.", "error")
        return redirect(url_for("index"))

    # Step 2: rhythm + melody constraints
    durations, applied_meter = apply_meter_durations(analysis["laghu_guru"], selected_meter)
    frequencies, applied_melody = get_frequency_sequence(selected_melody, len(syllables))

    # Step 3: audio synthesis
    ensure_generated_dir(GENERATED_DIR)
    output_name = f"chant_{uuid4().hex}.wav"
    output_path = GENERATED_DIR / output_name
    total_duration = synthesize_chant(durations, frequencies, output_path)

    short_explanation = (
        "The verse is split into syllable-like units, each labeled as laghu (short) or guru (long). "
        "The selected meter shapes duration, and the selected melody shapes pitch motion. "
        "A sine-wave based chanting signal is synthesized with tiny pauses between syllables."
    )

    return render_template(
        "result.html",
        original_verse=verse_text,
        syllables=syllables,
        laghu_guru=analysis["laghu_guru"],
        selected_meter=selected_meter,
        selected_melody=selected_melody,
        applied_meter=applied_meter,
        applied_melody=[round(freq, 2) for freq in applied_melody],
        audio_file=f"generated/{output_name}",
        total_duration=round(total_duration, 2),
        explanation=short_explanation,
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/how-it-works")
def how_it_works():
    return render_template("how_it_works.html")


@app.route("/limitations")
def limitations():
    return render_template("limitations.html")


if __name__ == "__main__":
    app.run(debug=True)
