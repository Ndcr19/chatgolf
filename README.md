# 🏌️ Asistente de Golf para Principiantes

Una aplicación web interactiva que ayuda a los jugadores de golf principiantes a elegir el palo adecuado según la distancia y las condiciones del juego.

## 🚀 Características

- Interfaz de chat intuitiva y fácil de usar
- Recomendaciones de palos basadas en la distancia y condiciones del juego
- Diseño responsivo que funciona en dispositivos móviles y de escritorio
- Procesamiento de lenguaje natural para entender consultas en español

## 🛠️ Requisitos Previos

- Node.js (v16 o superior)
- npm (v8 o superior) o yarn
- Python 3.8 o superior (para el backend)

## 🚀 Instalación

### Frontend

1. Clona el repositorio:
   ```bash
   git clone https://github.com/tu-usuario/golf-assistant.git
   cd golf-assistant
   ```

2. Instala las dependencias:
   ```bash
   npm install
   ```

3. Inicia el servidor de desarrollo:
   ```bash
   npm run dev
   ```

### Backend

1. Navega al directorio del backend:
   ```bash
   cd backend
   ```

2. Crea un entorno virtual (recomendado):
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

4. Instala el modelo de lenguaje de spaCy en español:
   ```bash
   python -m spacy download es_core_news_sm
   ```

5. Inicia el servidor de backend:
   ```bash
   python app.py
   ```

## 🌐 Uso

1. Abre tu navegador y ve a `http://localhost:5173`
2. Escribe tu consulta en el campo de mensaje, por ejemplo:
   - "Estoy a 150 yardas del hoyo en el fairway"
   - "¿Qué palo debo usar para 100 metros en rough?"
   - "Tengo viento en contra y estoy a 200 yardas"

## 🛠️ Estructura del Proyecto

```
golf-assistant/
├── src/
│   ├── components/     # Componentes de React
│   ├── services/       # Servicios API
│   ├── types/          # Definiciones de TypeScript
│   ├── utils/          # Utilidades
│   ├── App.tsx         # Componente principal
│   └── main.tsx        # Punto de entrada
├── backend/
│   ├── app.py          # Servidor Flask
│   └── requirements.txt # Dependencias de Python
└── public/             # Archivos estáticos
```

## 📝 Licencia

Este proyecto está bajo la Licencia MIT.
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs['recommended-typescript'],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])

# 🏌️ Asistente de Golf para Principiantes

Una aplicación web interactiva que ayuda a los jugadores de golf principiantes a elegir el palo adecuado según la distancia, el terreno, la elevación y su estado emocional, e incluye un modo de conocimiento especializado en golf (reglas, historia, tours, jugadores, equipamiento) usando Gemini.

---

## 🚀 Características

- Interfaz de chat intuitiva y fácil de usar (React).
- **Modo juego**:
  - Recomendaciones de palos basadas en distancia, unidad, terreno y elevación.
  - Capa emocional opcional con mensajes motivacionales.
  - Procesamiento de lenguaje natural para entender consultas en español.
- **Modo conocimiento**:
  - Respuestas sobre historia del golf, reglas R&A/USGA, equipamiento, tours y jugadores.
  - Uso de la API de Gemini (Google AI) con guardrails para limitar el contexto SOLO a golf.
- Diseño responsivo que funciona en dispositivos móviles y escritorio.
- Arquitectura ligera: Flask + NLP clásico (spaCy, heurísticas, Word2Vec opcional) + Gemini.

---

## 🛠️ Requisitos previos

### Software

- **Python 3.10+** (recomendado 3.10 o 3.11)
- **Node.js 18+** y **npm**
- Git (opcional, pero recomendado)

### Cuenta y API Key de Google (Gemini)

1. Ir a **Google AI Studio** o **Google Cloud Console**.
2. Activar la **Generative Language API** para tu proyecto.
3. Crear una **API Key**.
4. Guardar la clave (se usará en [backend/.env](cci:7://file:///Proyectos/golf-assistant/backend/.env:0:0-0:0)).

---

## 📂 Estructura del proyecto

- `backend/`
  - [app.py](cci:7://file:///d:/Proyectos/golf-assistant/backend/app.py:0:0-0:0)  
    Servidor Flask (API REST). Maneja:
    - Endpoints del modo juego (`/api/recommend`, `/api/unit`, `/api/emo`, `/api/greet`, `/api/health`).
    - Endpoint del modo conocimiento (`/api/llm/chat`) que llama a Gemini.
  - [golf_assistant.py](cci:7://file:///d:/Proyectos/golf-assistant/backend/golf_assistant.py:0:0-0:0)  
    Lógica del **modo juego**:
    - Extracción de distancia, unidad, terreno, elevación.
    - Reglas de recomendación de palos.
    - Manejo de contexto (distancia sin unidad → se pregunta unidad → se usa distancia pendiente).
  - [nlp/nlp_utils.py](cci:7://file:///d:/Proyectos/golf-assistant/backend/nlp/nlp_utils.py:0:0-0:0)  
    Capa NLP auxiliar:
    - [analyze_sentiment](cci:1://file:///d:/Proyectos/golf-assistant/backend/nlp/nlp_utils.py:81:0-97:12): heurística + `pysentimiento` opcional (`NEG`, `NEU`, `POS`).
    - [generate_motivational_snippet](cci:1://file:///d:/Proyectos/golf-assistant/backend/nlp/nlp_utils.py:99:0-156:32): genera frases breves motivacionales (T5 pequeño + plantillas).
  - [semantics/embedding.py](cci:7://file:///d:/Proyectos/golf-assistant/backend/semantics/embedding.py:0:0-0:0)  
    Embeddings de Word2Vec:
    - Entrena/carga un modelo Word2Vec pequeño con un corpus temático de golf.
    - Mapea tokens a conceptos (`fairway`, `rough`, `bunker`, `green`, `tee`) para robustecer la detección de terreno.
  - `requirements.txt`  
    Dependencias del backend (Flask, spaCy, gensim, python-dotenv, google-genai, etc.).
  - [.env](cci:7://file:///Proyectos/golf-assistant/backend/.env:0:0-0:0)  
    Variables de entorno (clave de Gemini, flags como `EMO_LAYER`).

- `src/`
  - [App.tsx](cci:7://file:///d:/Proyectos/golf-assistant/src/App.tsx:0:0-0:0)  
    Componente raíz de React:
    - Maneja mensajes, modo (`game` | `knowledge`), unidad (`yardas|metros|pies`), capa emocional.
    - Llama al backend a través de `golfAssistantService`.
  - `components/`  
    Componentes de la UI: Header, ChatMessages, MessageInput, UnitBubble, EmotionBubble.
  - [App.css](cci:7://file:///d:/Proyectos/golf-assistant/src/App.css:0:0-0:0) y CSS de componentes  
    Tema visual:
    - Modo juego: verdes suaves.
    - Modo conocimiento: amarillos suaves.
    - Degradados y foco extra cuando la capa emocional está activa.

---

## 🌱 Entornos: `venv` y [.env](cci:7://file:///Proyectos/golf-assistant/backend/.env:0:0-0:0)

### `venv` – Entorno virtual de Python

`venv` es una carpeta interna (`backend/venv/`) que contiene una instalación aislada de Python para este proyecto.

Ventajas:

- No ensucia la instalación global de Python.
- Evita conflictos de versiones entre proyectos.
- Aísla las dependencias del backend.

**Creación y activación (Windows, PowerShell):**

```bash
cd backend
python -m venv venv             # crear entorno virtual
.\venv\Scripts\activate         # activar entorno
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

Siempre que quieras ejecutar el backend:

bash
cd backend
.\venv\Scripts\activate
python app.py
.env
 – Variables de entorno
Archivo de texto en 
backend/.env
. Contiene la configuración sensible, principalmente la API Key de Gemini.

Ejemplo típico:

env
GOOGLE_API_KEY=TU_CLAVE_DE_GEMINI
# GEMINI_API_KEY=TU_CLAVE_DE_GEMINI   # opcional
# EMO_LAYER=on                        # activar capa emocional en modo juego
Se carga en 
app.py
 con load_dotenv().
No debe subirse a Git (normalmente en .gitignore).
Si modificas 
.env
, reinicia el backend para aplicar los cambios.
⚙️ Instalación y ejecución
Backend (Flask + NLP + Gemini)
Crear y activar el entorno virtual, instalar dependencias:
bash
cd backend
python -m venv venv
.\venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Crear 
backend/.env
 con tu API Key:
env
GOOGLE_API_KEY=TU_CLAVE_AQUI
# GEMINI_API_KEY=TU_CLAVE_AQUI
# EMO_LAYER=on
Ejecutar el backend:
bash
cd backend
.\venv\Scripts\activate
python app.py
El backend escuchará en http://127.0.0.1:5000.
Probar el health check:
bash
curl http://localhost:5000/api/health
Frontend (React)
Instalar dependencias:
bash
cd D:\Proyectos\golf-assistant
npm install
Ejecutar en modo desarrollo:
bash
npm run dev
Normalmente se sirve en http://localhost:5173.
Orden recomendado:
Levantar primero el backend (python app.py).
Luego ejecutar el frontend (npm run dev).
Abrir el navegador y visitar http://localhost:5173.
🔌 Endpoints del backend
/api/health (GET)
Verifica el estado del backend.
/api/greet (GET)
Devuelve un saludo inicial del modo juego y el estado actual:
message: texto de saludo.
unit: unidad (yardas|metros|pies|null).
emo: booleano (capa emocional activa o no).
/api/recommend (POST) – Modo juego
Entrada:

json
{ "message": "Estoy a 120 metros en el rough" }
Flujo:

Llama a 
GolfAssistant.process_message(message)
.
Extrae distancia, unidad, terreno, elevación.
Recomienda el palo más adecuado.
Si EMO_LAYER=on, añade un snippet motivacional.
Respuesta:

json
{
  "message": "Te recomiendo usar ...",
  "status": "success",
  "terminated": false,
  "requireGreeting": false,
  "unit": "yardas",
  "emo": true
}
/api/unit (POST)
Cambia la unidad de la sesión.
Entrada:

json
{ "unit": "yardas" }
/api/emo (POST)
Activa o desactiva la capa emocional (modo juego).
Entrada:

json
{ "emo": "on" } 
Valores aceptados: "on", "off", "true", "false".

/api/llm/chat (POST) – Modo conocimiento (Gemini)
Entrada:

json
{ "message": "¿Dónde nació el golf?" }
Flujo:

Si el texto es un saludo (hola, etc.), responde un saludo especial sin llamar al LLM.
Si no es saludo:
Verifica 
_golf_in_domain(text)
:
Usa palabras clave de golf (golf, driver, hoyo, bola, alivio, penalización, etc.).
Si no coincide → responde “Puedo ayudarte solo con temas de golf…” sin llamar a Gemini.
Si es “in-domain”:
Prepara un system_prompt restrictivo que dice que solo debe hablar de golf.
Llama a Gemini (SDK nuevo, SDK antiguo o REST fallback).
Devuelve el texto de respuesta junto con el estado del guardrail._
Ejemplo de respuesta:

json
{
  "status": "success",
  "guardrail": "in-domain",
  "answer": "El golf se originó en Escocia...",
  "provider": "google-genai"
}
🧠 NLP en modo juego
spaCy (es_core_news_sm)
Cargado en 
GolfAssistant.init
:

python
self.nlp = spacy.load("es_core_news_sm")
Provee tokenización, lemas, POS, dependencias.
Actualmente se usa principalmente como base; la extracción está implementada con regex + diccionarios para mantener el backend ligero.
Puede ampliarse usando doc = self.nlp(text) y reglas más avanzadas si se requiere.
Extracción de información
En 
golf_assistant.py
:

extract_distance(text)
 → primer número en el texto.
detect_unit(text)
 → yardas, metros, pies, o frases como “usemos yardas”.
determine_terrain(text)
:
Diccionario de sinónimos (fairway, rough, bunker, tee, green).
Robustez a typos como "farway".
Embeddings Word2Vec si están disponibles.
determine_elevation(text)
 → subida, bajada, plano.
convert_to_yards(value, unit)
 → yardas.
adjust_distance_for_elevation(distance, elevation)
 → ±10%.
Embeddings – Word2Vec
En 
semantics/embedding.py
:

DEFAULT_CORPUS contiene oraciones sobre palos, distancias, terreno, viento…
train_default_model
:
Entrena un Word2Vec pequeño y lo guarda en models/word2vec_golf.model.
load_or_train_model
:
Carga el modelo si existe, o lo entrena si no.
EmbeddingMapper
:
map_token_to_concept(token, concepts, threshold)
:
Mapea tokens de usuario a conceptos de golf según similitud.
Integración:
GolfAssistant
 usa el mapper cuando las reglas de sinónimos no bastan para detectar el terreno.
gensim es opcional; si no está instalado, la app sigue funcionando con reglas clásicas.

Capa emocional y pysentimiento
En 
nlp_utils.py
:

analyze_sentiment(text)
:
Usa primero 
_heuristic_sentiment
 (heurística basada en palabras clave).
Si el resultado es NEU, intenta usar pysentimiento:
from pysentimiento import create_analyzer
analyzer = create_analyzer(task="sentiment", lang="es")
analyzer.predict(text) → NEG, NEU, POS.
Si no está instalado o falla, se queda con la heurística.
generate_motivational_snippet(context_hint, sentiment)
:
Intenta usar T5 español (“mrm8488/t5-small-spanish”).
Si falla, usa plantillas de:
calma,
ánimo,
entusiasmo._
Uso en juego:

Si EMO_LAYER=on, 
GolfAssistant
 llama a 
analyze_sentiment
 y a 
generate_motivational_snippet
 para añadir frases motivacionales según el contexto y sentimiento (por ejemplo, tras un mal golpe o en green).
🖥️ Frontend – Modos y tema visual
En 
src/App.tsx
:

mode: 'game' | 'knowledge' controla el comportamiento:
game → /api/recommend, con controles de unidad y emoción.
knowledge → /api/llm/chat, sin controles extra.
unit (yardas|metros|pies|null) y emo (boolean) se sincronizan con el backend (/api/unit, /api/emo).
Header
 muestra el modo actual y la unidad (solo en modo juego).
UnitBubble
 y EmotionBubble se muestran solo en modo juego.
En 
App.css
:

.app.mode-game → tema verde claro, burbujas verdes.
.app.mode-knowledge → tema amarillo/dorado.
.app.mode-game.emo-on → degradado radial verde (foco visual).
Botón de enviar y header usan variables CSS (--accent, --header-bg) que cambian según el modo.
🚀 Resumen rápido de uso
Configura 
backend/.env
 con tu GOOGLE_API_KEY.
Crea y activa el venv, instala dependencias y ejecuta python app.py.
Desde la raíz del proyecto, ejecuta npm install y luego npm run dev.
Abre http://localhost:5173:
Usa modo juego para recibir recomendaciones de palos.
Cambia a modo conocimiento para preguntar sobre reglas, historia o contexto del golf.

```
