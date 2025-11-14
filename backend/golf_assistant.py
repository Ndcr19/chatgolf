import spacy
import re
import os
import sys

# Hacer disponible el módulo semantics/embedding.py cuando se ejecuta desde app.py
_SEMANTICS_DIR = os.path.join(os.path.dirname(__file__), 'semantics')
if _SEMANTICS_DIR not in sys.path:
    sys.path.append(_SEMANTICS_DIR)
try:
    from embedding import get_embedding_mapper  # type: ignore
except Exception:
    get_embedding_mapper = None  # type: ignore

# Cargar utilidades NLP (sentimiento y generación) de forma perezosa y segura
_NLP_DIR = os.path.join(os.path.dirname(__file__), 'nlp')
if _NLP_DIR not in sys.path:
    sys.path.append(_NLP_DIR)
try:
    from nlp_utils import analyze_sentiment, generate_motivational_snippet  # type: ignore
except Exception:
    analyze_sentiment = None  # type: ignore
    generate_motivational_snippet = None  # type: ignore

class GolfAssistant:
    def __init__(self):
        # Cargar el modelo de español de Spacy
        try:
            self.nlp = spacy.load("es_core_news_sm")
        except OSError:
            # Si el modelo no está instalado, intentar instalarlo
            import subprocess
            import sys
            subprocess.check_call([sys.executable, "-m", "spacy", "download", "es_core_news_sm"])
            self.nlp = spacy.load("es_core_news_sm")
        # Estado de conversación
        self.saludado = False
        self.terminated = False

        # Embeddings (opcional): mapper para mapeo semántico de términos
        self.embedding_mapper = get_embedding_mapper() if get_embedding_mapper else None
        
        # Preferencia de unidades del usuario: 'yardas' | 'metros' | 'pies' | None
        self.unit_pref = None
        self.pending_distance_raw = None
        self.pending_terrain = None
        self.pending_elevation = None

        # Feature flag para capa emocional (modelos HF): 'on' para habilitar, default 'off'
        self.emo_layer_enabled = os.getenv('EMO_LAYER', 'off').lower() == 'on'
        
        # Definir rangos de distancia para cada palo (en yardas)
        self.club_ranges = {
            "Driver": (200, 280),
            "Madera 3": (180, 230),
            "Madera 5": (170, 220),
            "Hierro 3": (160, 210),
            "Hierro 4": (150, 200),
            "Hierro 5": (140, 180),
            "Hierro 6": (130, 170),
            "Hierro 7": (120, 160),
            "Hierro 8": (110, 150),
            "Hierro 9": (100, 140),
            "Pitching Wedge (PW)": (80, 120),
            "Sand Wedge (SW)": (60, 100),
            "Lob Wedge (LW)": (40, 80),
            "Putter": (0, 40)
        }
        
        # Diccionario de sinónimos para términos de golf
        self.terrain_synonyms = {
            "fairway": ["fairway", "farway", "calle", "callejón", "pista"],
            "rough": ["rough", "hierba", "maleza", "pasto", "césped alto"],
            "bunker": ["bunker", "trampa de arena", "arena", "arenero", "trampa"],
            "tee": ["tee", "salida", "punto de salida", "lanzamiento"],
            "green": ["green", "verde", "copa", "bandera", "hoyo"]
        }
        
        self.elevation_terms = {
            "subida": ["subir", "ascender", "arriba", "elevado", "cuesta arriba"],
            "bajada": ["bajar", "descender", "abajo", "hacia abajo", "cuesta abajo"],
            "plano": ["plano", "nivel", "igualado", "llano"]
        }

    def _is_greeting(self, text: str) -> bool:
        text = text.lower()
        greetings = [
            'hola', 'buenos días', 'buenas tardes', 'buenas noches', 'hey', 'holi', 'que tal', 'qué tal'
        ]
        return any(g in text for g in greetings)

    def _is_farewell(self, text: str) -> bool:
        text = text.lower()
        farewells = [
            'salir', 'adiós', 'adios', 'chao', 'hasta luego', 'gracias', 'bye', 'nos vemos'
        ]
        return any(f in text for f in farewells)

    def extract_distance(self, text):
        """
        Extrae la distancia (número) del texto. No convierte unidades.
        """
        # Buscar primer número entero en el texto
        m = re.search(r'(\d+)', text.lower())
        if not m:
            return None
        try:
            return int(m.group(1))
        except Exception:
            return None

    def detect_unit(self, text):
        """Detecta unidad mencionada explícitamente en el texto."""
        t = text.lower()
        # Yardas
        if re.search(r'\b(yds?|yardas?)\b', t):
            return 'yardas'
        # Metros
        if re.search(r'\b(metros?|mts?\b|\bm\b)', t):
            return 'metros'
        # Pies
        if re.search(r'\b(pies|ft|feet)\b', t):
            return 'pies'
        # Frases de configuración
        if 'usemos yardas' in t or 'en yardas' in t or 'yardas por favor' in t:
            return 'yardas'
        if 'usemos metros' in t or 'en metros' in t or 'metros por favor' in t:
            return 'metros'
        if 'usemos pies' in t or 'en pies' in t or 'pies por favor' in t:
            return 'pies'
        return None

    def convert_to_yards(self, value, unit):
        """Convierte un valor numérico a yardas según la unidad indicada."""
        if unit == 'yardas' or unit is None:
            return int(value)
        if unit == 'metros':
            return int(round(value * 1.09361))
        if unit == 'pies':
            return int(round(value / 3.0))  # 1 yarda = 3 pies
        return int(value)

    def determine_terrain(self, text):
        """
        Determina el tipo de terreno basado en el texto.
        """
        text_lower = text.lower()
        
        for terrain, synonyms in self.terrain_synonyms.items():
            for synonym in synonyms:
                if synonym in text_lower:
                    return terrain
        # Si no se detecta por reglas, intentar con embeddings (si disponible)
        if self.embedding_mapper and getattr(self.embedding_mapper, 'is_ready', False):
            # Tokens alfabéticos
            tokens = re.findall(r"\b[a-záéíóúñ]+\b", text_lower)
            candidate_concepts = ["fairway", "rough", "bunker", "green", "tee"]
            for tok in tokens:
                mapped = self.embedding_mapper.map_token_to_concept(tok, candidate_concepts, threshold=0.6)
                if mapped:
                    return mapped
        return None

    def determine_elevation(self, text):
        """
        Determina la elevación basada en el texto.
        """
        text_lower = text.lower()
        
        for elevation, terms in self.elevation_terms.items():
            for term in terms:
                if term in text_lower:
                    return elevation
        return None

    def adjust_distance_for_elevation(self, distance, elevation):
        """
        Ajusta la distancia según la elevación.
        """
        if elevation == "subida":
            return int(distance * 1.1)  # Aumentar 10% para subidas
        elif elevation == "bajada":
            return int(distance * 0.9)  # Reducir 10% para bajadas
        return distance

    def recommend_club(self, distance, terrain=None, elevation=None):
        """
        Recomienda un palo basado en la distancia, terreno y elevación.
        """
        if distance is None:
            return "No pude determinar la distancia. Por favor, indícame a cuántos metros/yardas está el hoyo."
        
        # Ajustar distancia según la elevación
        if elevation:
            distance = self.adjust_distance_for_elevation(distance, elevation)
        
        # Encontrar el palo apropiado
        for club, (min_dist, max_dist) in self.club_ranges.items():
            if min_dist <= distance <= max_dist:
                # Ajustar según el terreno si es necesario
                if terrain == "rough" and "Wedge" not in club:
                    # Usar un palo con más loft en el rough
                    for next_club, (next_min, next_max) in self.club_ranges.items():
                        if next_min == min_dist + 10 and next_max == max_dist + 10:
                            return f"Te recomiendo usar {next_club} (ajustado por rough)."
                return f"Te recomiendo usar {club}."
        
        # Si la distancia está fuera de rango
        if distance > max(self.club_ranges.values(), key=lambda x: x[1])[1]:
            return "La distancia es demasiado larga para cualquier palo. Considera acercarte más al hoyo."
        else:
            return "Usa el putter para distancias cortas."

    def process_message(self, message):
        """
        Procesa un mensaje y devuelve una respuesta, controlando saludo inicial
        y finalización por despedida.
        """
        text = message.strip()

        # Si ya se terminó la sesión, notificarlo
        if self.terminated:
            return "La sesión ha finalizado. Vuelve a saludar para iniciar una nueva conversación. 👋"

        # Detectar despedida antes que cualquier otra cosa
        if self._is_farewell(text):
            self.terminated = True
            return "¡Hasta luego! Que tengas un excelente juego. ¡Swing fácil! 🏌️‍♂️"

        # Control de saludo inicial
        if not self.saludado:
            if self._is_greeting(text):
                self.saludado = True
                return (
                    "¡Hola! Soy tu asistente de golf personal. Estoy aquí para ayudarte a elegir el palo adecuado para tu siguiente golpe.\n\n"
                    "Puedes decirme cosas como:\n"
                    "• 'Estoy a 150 yardas del hoyo en el fairway'\n"
                    "• 'Tengo 90 yardas hasta el green con viento en contra'\n"
                    "• 'Estoy en el rough a 120 yardas'"
                )
            else:
                return "¡Hola! Soy tu asistente de golf. Por favor, salúdame y cuéntame qué necesitas. 😊"

        # Detectar y actualizar preferencia de unidades si el usuario la menciona
        unit_in_msg = self.detect_unit(text)
        if unit_in_msg:
            self.unit_pref = unit_in_msg

        # Extraer información del mensaje
        distance_raw = self.extract_distance(text)
        terrain = self.determine_terrain(text)
        elevation = self.determine_elevation(text)
        
        # Si había distancia pendiente y ahora llega la unidad sin nueva distancia, úsala
        if getattr(self, 'pending_distance_raw', None) is not None and (unit_in_msg or self.unit_pref) and distance_raw is None:
            unit_to_use = unit_in_msg or self.unit_pref
            distance = self.convert_to_yards(self.pending_distance_raw, unit_to_use)
            use_terrain = terrain or getattr(self, 'pending_terrain', None)
            use_elevation = elevation or getattr(self, 'pending_elevation', None)
            recommendation = self.recommend_club(distance, use_terrain, use_elevation)
            response = f"{recommendation}\n\n"
            if (unit_in_msg or self.unit_pref) and (unit_in_msg or self.unit_pref) != 'yardas':
                response += f"Distancia detectada: {distance} yardas (convertido desde {(unit_in_msg or self.unit_pref)}).\n"
            else:
                response += f"Distancia detectada: {distance} yardas.\n"
            if use_terrain:
                response += f"Terreno detectado: {use_terrain}.\n"
            if use_elevation:
                response += f"Elevación: {use_elevation}.\n"
            # limpiar pendientes
            self.pending_distance_raw = None
            self.pending_terrain = None
            self.pending_elevation = None
            return response.strip()
        
        # Si el usuario indica que está en el green, recomendar putter incluso sin distancia
        if terrain == "green" and distance_raw is None:
            response = "Usa el putter para finalizar en green.\n\n"
            if self.emo_layer_enabled:
                try:
                    if analyze_sentiment is not None:
                        sent = analyze_sentiment(text)
                        # Preferimos entusiasmo si POS; calma/ánimo si NEG/NEU
                        gen = generate_motivational_snippet('en green', sentiment=sent) if generate_motivational_snippet else None
                        if gen:
                            response += gen.strip()
                except Exception:
                    pass
            return response.strip()
        
        # Si no hay distancia pero la capa emocional está activa, responder empáticamente
        if distance_raw is None and self.emo_layer_enabled:
            try:
                sent = analyze_sentiment(text) if analyze_sentiment is not None else None
            except Exception:
                sent = None
            hint = ''
            if terrain:
                hint += f"terreno {terrain}"
            if elevation:
                hint += f" con {elevation}"
            try:
                snippet = generate_motivational_snippet(hint, sentiment=sent) if generate_motivational_snippet else None
            except Exception:
                snippet = None
            if not snippet:
                snippet = "Respira hondo, el siguiente golpe es una nueva oportunidad."
            ask = "Cuando puedas, dime la distancia aproximada y la unidad (yardas, metros o pies) para recomendarte un palo."
            return f"{snippet}\n\n{ask}"
        
        # Si el usuario ingresó solo un número y no hay unidad definida, pedirla y guardar contexto
        if distance_raw is not None and self.unit_pref is None and unit_in_msg is None:
            self.pending_distance_raw = distance_raw
            self.pending_terrain = terrain
            self.pending_elevation = elevation
            return ("¿En qué unidades prefieres trabajar (yardas, metros o pies)? "
                    "Por ejemplo: 'usemos yardas'.")

        # Convertir distancia a yardas usando la preferencia (o lo mencionado en el mensaje)
        distance = None
        if distance_raw is not None:
            unit_to_use = unit_in_msg or self.unit_pref or 'yardas'
            distance = self.convert_to_yards(distance_raw, unit_to_use)

        # Generar recomendación
        recommendation = self.recommend_club(distance, terrain, elevation)
        
        # Construir respuesta
        response = f"{recommendation}\n\n"
        
        if distance is not None:
            # Indicar la unidad interpretada si el usuario no habló en yardas
            if (unit_in_msg or self.unit_pref) and (unit_in_msg or self.unit_pref) != 'yardas':
                response += f"Distancia detectada: {distance} yardas (convertido desde {(unit_in_msg or self.unit_pref)}).\n"
            else:
                response += f"Distancia detectada: {distance} yardas.\n"
        if terrain:
            response += f"Terreno detectado: {terrain}.\n"
        if elevation:
            response += f"Elevación: {elevation}.\n"

        # Capa emocional (opt-in por variable de entorno)
        if self.emo_layer_enabled:
            try:
                if analyze_sentiment is not None:
                    sent = analyze_sentiment(text)
                    snippet = None
                    # Añadimos motivación solo cuando hay tono negativo; opcionalmente refuerzo si POS
                    if sent == 'NEG':
                        hint = ''
                        if terrain:
                            hint += f"terreno {terrain}"
                        if elevation:
                            hint += f" con {elevation}"
                        snippet = generate_motivational_snippet(hint, sentiment=sent) if generate_motivational_snippet else None
                        if not snippet:
                            snippet = "No te preocupes por el último tiro, confía en tu swing. 💪"
                    elif sent == 'POS':
                        # Refuerzo breve y positivo (sin modelo si falla)
                        fallback = "¡Buen ritmo! Mantén la confianza en cada golpe. ⛳"
                        gen = generate_motivational_snippet('', sentiment=sent) if generate_motivational_snippet else None
                        snippet = gen or fallback
                    if snippet:
                        response += f"\n{snippet.strip()}"
            except Exception:
                # No interrumpir la respuesta si falla la capa emocional
                pass

        return response.strip()

# Ejemplo de uso
if __name__ == "__main__":
    assistant = GolfAssistant()
    print("Bienvenido al Asistente de Golf. Escribe 'salir' para terminar.")
    
    while True:
        message = input("\n¿En qué puedo ayudarte hoy? ")
        if message.lower() in ['salir', 'exit', 'q']:
            break
            
        response = assistant.process_message(message)
        print("\n" + response)



