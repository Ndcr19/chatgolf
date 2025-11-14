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



```
