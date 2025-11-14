from __future__ import annotations
from typing import List, Dict, Optional, Tuple
import os


try:
    from gensim.models import Word2Vec
except Exception:  # gensim opcional, no romper si no está
    Word2Vec = None  


MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models')
MODEL_PATH = os.path.join(MODELS_DIR, 'word2vec_golf.model')

# Corpus inicial temático de golf (se irá ampliando con el tiempo)
# Cada oración representa contexto: palos, distancias, terreno, condiciones, acciones
DEFAULT_CORPUS: List[List[str]] = [
    ["driver", "distancia", "muylarga", "salida", "tee"],
    ["madera3", "distancia", "muylarga", "viento", "salida"],
    ["madera5", "distancia", "larga", "fairway"],
    ["hierro3", "distancia", "larga", "fairway"],
    ["hierro4", "distancia", "larga", "fairway"],
    ["hierro5", "distancia", "larga", "fairway"],
    ["hierro6", "distancia", "media", "fairway"],
    ["hierro7", "distancia", "media", "fairway", "approach"],
    ["hierro8", "distancia", "corta", "approach", "green"],
    ["hierro9", "distancia", "corta", "approach", "green"],
    ["pw", "wedge", "approach", "corta", "green"],
    ["sw", "sandwedge", "bunker", "arena", "salida"],
    ["lw", "lobwedge", "corta", "elevada", "green"],
    ["putter", "green", "precision", "muycorta"],
    ["fairway", "cesped", "corto", "limpio", "control"],
    ["rough", "cesped", "alto", "pasto", "maleza"],
    ["bunker", "arena", "trampa", "salida"],
    ["green", "bandera", "hoyo", "rodar"],
    ["tee", "salida", "inicial"],
    ["viento", "fuerte", "en_contra", "reduce", "distancia"],
    ["viento", "a_favor", "aumenta", "distancia"],
    ["viento", "lateral", "control", "direcion"],
    ["subida", "cuesta_arriba", "aumenta", "esfuerzo"],
    ["bajada", "cuesta_abajo", "reduce", "esfuerzo"],
    ["fringe", "anillo", "borde", "green"],
]


def ensure_models_dir():
    if not os.path.isdir(MODELS_DIR):
        os.makedirs(MODELS_DIR, exist_ok=True)


class EmbeddingMapper:
    def __init__(self, model: Optional[Word2Vec]):
        self.model = model

    @property
    def is_ready(self) -> bool:
        return self.model is not None

    def most_similar(self, term: str, topn: int = 5) -> List[Tuple[str, float]]:
        if not self.is_ready or term not in self.model.wv:  # type: ignore[attr-defined]
            return []
        try:
            return self.model.wv.most_similar(term, topn=topn)  # type: ignore[return-value]
        except Exception:
            return []

    def map_token_to_concept(self, token: str, concepts: List[str], threshold: float = 0.6) -> Optional[str]:
        """Mapea un token al concepto más cercano (si supera el umbral)"""
        if not self.is_ready or token not in self.model.wv:  # type: ignore[attr-defined]
            return None
        best_concept = None
        best_score = -1.0
        for c in concepts:
            if c in self.model.wv:  # type: ignore[attr-defined]
                try:
                    score = float(self.model.wv.similarity(token, c))  # type: ignore[arg-type]
                except Exception:
                    score = -1.0
                if score > best_score:
                    best_score = score
                    best_concept = c
        if best_concept is not None and best_score >= threshold:
            return best_concept
        return None


def train_default_model(vector_size: int = 100, window: int = 5, min_count: int = 1, sg: int = 1, epochs: int = 35) -> Optional[Word2Vec]:
    if Word2Vec is None:
        return None
    ensure_models_dir()
    model = Word2Vec(
        sentences=DEFAULT_CORPUS,
        vector_size=vector_size,
        window=window,
        min_count=min_count,
        workers=4,
        sg=sg,
        epochs=epochs,
    )
    try:
        model.save(MODEL_PATH)
    except Exception:
        pass
    return model


def load_or_train_model() -> Optional[Word2Vec]:
    if Word2Vec is None:
        return None
    ensure_models_dir()
    if os.path.exists(MODEL_PATH):
        try:
            return Word2Vec.load(MODEL_PATH)
        except Exception:
            # Si falla la carga, reentrenar
            return train_default_model()
    else:
        return train_default_model()


def get_embedding_mapper() -> EmbeddingMapper:
    model = load_or_train_model()
    return EmbeddingMapper(model)
