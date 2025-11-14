from __future__ import annotations
import threading
from typing import Optional
import random

# Lazy singletons protected by a lock to avoid double-loading
_analyzer = None
_analyzer_lock = threading.Lock()

_t5_tokenizer = None
_t5_model = None
_t5_lock = threading.Lock()


def get_sentiment_analyzer():
    """Load pysentimiento analyzer for Spanish sentiment (NEG/NEU/POS)."""
    global _analyzer
    if _analyzer is not None:
        return _analyzer
    with _analyzer_lock:
        if _analyzer is None:
            from pysentimiento import create_analyzer  # heavy import
            _analyzer = create_analyzer(task="sentiment", lang="es")
    return _analyzer


def get_t5_generator(model_name: str = "mrm8488/t5-small-spanish"):
    """Load a small Spanish T5 model for short text generation."""
    global _t5_tokenizer, _t5_model
    if _t5_tokenizer is not None and _t5_model is not None:
        return _t5_tokenizer, _t5_model
    with _t5_lock:
        if _t5_tokenizer is None or _t5_model is None:
            from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
            _t5_tokenizer = AutoTokenizer.from_pretrained(model_name)
            _t5_model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    return _t5_tokenizer, _t5_model


def _heuristic_sentiment(text: str) -> str:
    low = text.lower()
    if any(x in low for x in [
        "😡",
        "frustrad",
        "enoja",
        "molest",
        "malo",
        "odio",
        "fallo",
        "fallé",
        "le di mal",
        "le di muy mal",
        "pegué mal",
        "pegue mal",
        "shank",
        "slice feo",
        "hook feo",
        "duff",
        "tope",
        "topé",
        "topé la bola",
        "topp"
    ]):
        return "NEG"
    if any(x in low for x in [
        "😀",
        "feliz",
        "content",
        "mejor",
        "bien",
        "excelente",
        "logré",
        "buen golpe",
        "salió bien",
        "qué bien",
        "que bien",
    ]):
        return "POS"
    return "NEU"


def analyze_sentiment(text: str) -> str:
    """Return 'NEG', 'NEU' or 'POS' using pysentimiento."""
    try:
        h = _heuristic_sentiment(text)
    except Exception:
        h = "NEU"
    if h != "NEU":
        return h
    try:
        analyzer = get_sentiment_analyzer()
        res = analyzer.predict(text)
        out = getattr(res, "output", None)
        if out in ("NEG", "NEU", "POS"):
            return out
    except Exception:
        pass
    return h

def generate_motivational_snippet(context_hint: str = "", sentiment: Optional[str] = None) -> Optional[str]:
    """Generate a very short motivational Spanish sentence. Returns None on failure.
    Use small length to keep it snappy.
    """
    try:
        tokenizer, model = get_t5_generator()
        prompt = "Escribe una frase motivacional corta para un golfista. "
        if context_hint:
            prompt += f"Contexto: {context_hint}. "
        prompt += "Máximo una oración."
        inputs = tokenizer(prompt, return_tensors="pt")
        output = model.generate(
            **inputs,
            max_new_tokens=22,
            do_sample=True,
            top_p=0.9,
            temperature=0.7,
            no_repeat_ngram_size=2,
            num_return_sequences=1,
        )
        text = tokenizer.decode(output[0], skip_special_tokens=True).strip()
        # Ensure it's a single short line
        if len(text) > 160:
            text = text[:160].rstrip(" .") + "."
        if text:
            return text
    except Exception:
        pass

    # Template-based fallback with some variety
    calm = [
        "Respira hondo, el siguiente golpe es una nueva oportunidad.",
        "Tómate un segundo, enfoca tu rutina y confía en tu swing.",
        "Mantén la calma, el ritmo constante hace la diferencia.",
        "Relaja los hombros y visualiza el tiro. Tienes el control.",
    ]
    encouragement = [
        "No te detengas por un mal golpe, tu mejor tiro está por venir.",
        "Aprende del anterior y ataca este con decisión.",
        "Tu swing tiene potencial; confía y suelta el golpe.",
        "Buen enfoque: el siguiente contacto será sólido.",
    ]
    enthusiasm = [
        "¡Vamos! Ritmo suave y acelera a través de la bola.",
        "¡Excelente actitud! Enfoca la mira y golpea con confianza.",
        "¡Tienes todo para clavar este tiro!",
        "¡Esa energía te va a dar un gran impacto!",
    ]

    bucket = calm
    if sentiment == 'NEG':
        bucket = calm if random.random() < 0.6 else encouragement
    elif sentiment == 'POS':
        bucket = enthusiasm if random.random() < 0.7 else encouragement
    else:
        bucket = encouragement

    return random.choice(bucket)
