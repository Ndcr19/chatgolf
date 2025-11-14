from flask import Flask, jsonify, request
from flask_cors import CORS
import sys
import os
import requests
from dotenv import load_dotenv



# Add the parent directory to the path to import the GolfAssistant
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from golf_assistant import GolfAssistant

load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize the Golf Assistant
golf_assistant = GolfAssistant()

# Gemini provider setup
# New google-genai client (preferred)
try:
    from google import genai as genai_new
except Exception:
    genai_new = None

# Legacy google-generativeai SDK (fallback)
try:
    import google.generativeai as genai
except Exception:
    genai = None

# API key from env (.env is already loaded)
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')

# Preferred: new client
_genai_client = None
if genai_new is not None and GEMINI_API_KEY:
    try:
        _genai_client = genai_new.Client(api_key=GEMINI_API_KEY)
        # quick probe
        _ = _genai_client.models.count_tokens(model="models/gemini-1.5-flash", contents="ping")
    except Exception:
        _genai_client = None

# Fallback: legacy model handle
_gemini_model = None
if _genai_client is None and genai is not None and GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        for mid in ['gemini-1.0-pro', 'gemini-1.0-pro-latest', 'gemini-1.5-flash-8b', 'gemini-1.5-flash', 'gemini-1.5-flash-latest']:
            try:
                _gemini_model = genai.GenerativeModel(mid)
                _ = _gemini_model.count_tokens("ping")
                break
            except Exception:
                _gemini_model = None
    except Exception:
        _gemini_model = None

# Helper to generate via new client
_GENAI_MODEL_CANDIDATES = [
    'models/gemini-2.0-flash',
    'models/gemini-1.5-flash',
    'models/gemini-1.5-flash-8b',
    'models/gemini-1.0-pro'
]



def _genai_client_generate(prompt: str) -> str:
    last_error = None
    if _genai_client is None:
        raise RuntimeError('Cliente genai no disponible')
    for mid in _GENAI_MODEL_CANDIDATES:
        try:
            resp = _genai_client.models.generate_content(model=mid, contents=prompt)
            text = getattr(resp, 'text', None)
            if text:
                return text.strip()
        except Exception as e:
            last_error = str(e)
            continue
    raise RuntimeError(last_error or 'Modelos no disponibles en genai')

# REST fallback for Gemini
_REST_MODEL_CANDIDATES = [
    'gemini-2.0-flash',
    'gemini-1.5-flash-latest',
    'gemini-1.5-flash',
    'gemini-1.5-flash-8b',
    'gemini-1.0-pro',
    'gemini-1.0-pro-latest'
]
_REST_ENDPOINT_TEMPLATES = [
    'https://generativelanguage.googleapis.com/v1/models/{model}:generateContent',
    'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
]

def _gemini_rest_generate(prompt: str) -> str:
    if not GEMINI_API_KEY:
        raise RuntimeError('API key no configurada')
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": prompt}]
            }
        ]
    }
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": GEMINI_API_KEY
    }
    last_error = None
    for endpoint_tpl in _REST_ENDPOINT_TEMPLATES:
        for model_id in _REST_MODEL_CANDIDATES:
            url = endpoint_tpl.format(model=model_id)
            try:
                resp = requests.post(url, json=payload, headers=headers, timeout=30)
                if resp.status_code == 200:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if not candidates:
                        return ""
                    parts = candidates[0].get("content", {}).get("parts", [])
                    texts = [p.get("text", "") for p in parts if isinstance(p, dict)]
                    return "".join(texts).strip()
                elif resp.status_code == 404:
                    last_error = f"404 for {url}: {resp.text}"
                    continue
                else:
                    last_error = f"HTTP {resp.status_code} for {url}: {resp.text}"
                    if resp.status_code in (401, 403):
                        break
            except Exception as e:
                last_error = str(e)
                continue
    raise RuntimeError(last_error or 'REST fallback no disponible')

def _golf_in_domain(text: str) -> bool:
    t = (text or '').lower()
    keywords = [
        'golf', 'palo', 'driver', 'hierro', 'wedge', 'putter', 'green', 'fairway', 'rough', 'bunker', 'tee',
        'pga', 'dp world', 'liv', 'masters', 'open', 'us open', 'rules', 'reglas', 'r&a', 'usga', 'handicap',
        'hoyo', 'bandera', 'swing', 'approach', 'chip', 'putt', 'birdie', 'bogey', 'eagle', 'par', 'links',
        'bola', 'enterrada', 'alivio', 'dropear', 'injugable', 'penalización', 'campo', 'club'
    ]
    return any(k in t for k in keywords)

def _is_greeting(text: str) -> bool:
    t = (text or '').lower()
    greetings = ['hola', 'buenos dias', 'buenos días', 'buenas tardes', 'buenas noches', 'hey', 'holi', 'que tal', 'qué tal']
    return any(g in t for g in greetings)

@app.route('/api/greet', methods=['GET'])
def greet():
    """Simple greeting endpoint"""
    return jsonify({
        'message': '¡Hola! Soy tu asistente de golf. ¿En qué puedo ayudarte hoy?',
        'status': 'success',
        'terminated': getattr(golf_assistant, 'terminated', False),
        'requireGreeting': not getattr(golf_assistant, 'saludado', False),
        'unit': getattr(golf_assistant, 'unit_pref', None),
        'emo': getattr(golf_assistant, 'emo_layer_enabled', False)
    })

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """Get golf club recommendation based on user input"""
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({
            'error': 'No se proporcionó ningún mensaje',
            'status': 'error'
        }), 400
    
    try:
        # Process the message with the golf assistant
        response = golf_assistant.process_message(data['message'])
        
        return jsonify({
            'message': response,
            'status': 'success',
            'terminated': getattr(golf_assistant, 'terminated', False),
            'requireGreeting': not getattr(golf_assistant, 'saludado', False),
            'unit': getattr(golf_assistant, 'unit_pref', None),
            'emo': getattr(golf_assistant, 'emo_layer_enabled', False)
        })
    except Exception as e:
        return jsonify({
            'error': f'Error al procesar la solicitud: {str(e)}',
            'status': 'error'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'golf-assistant-api',
        'version': '1.0.0'
    })

@app.route('/api/unit', methods=['POST'])
def set_unit():
    """Set the preferred unit for the current session (yardas | metros | pies)."""
    data = request.get_json(silent=True) or {}
    unit = str(data.get('unit', '')).lower().strip()
    valid = {'yardas', 'metros', 'pies'}
    if unit not in valid:
        return jsonify({
            'status': 'error',
            'error': "Unidad inválida. Usa 'yardas', 'metros' o 'pies'."
        }), 400
    setattr(golf_assistant, 'unit_pref', unit)
    return jsonify({
        'status': 'success',
        'unit': unit
    })

@app.route('/api/emo', methods=['POST'])
def set_emo():
    """Enable/disable the emotional layer (models)."""
    data = request.get_json(silent=True) or {}
    value = str(data.get('emo', '')).lower().strip()
    if value not in {'on', 'off', 'true', 'false'}:
        return jsonify({
            'status': 'error',
            'error': "Valor inválido. Usa 'on'/'off' o 'true'/'false'."
        }), 400
    enabled = value in {'on', 'true'}
    setattr(golf_assistant, 'emo_layer_enabled', enabled)
    return jsonify({
        'status': 'success',
        'emo': enabled
    })

@app.route('/api/llm/chat', methods=['POST'])
def llm_chat():
    data = request.get_json(silent=True) or {}
    msgs = data.get('messages') or []
    user_text = ''
    if isinstance(msgs, list) and msgs:
        last = msgs[-1]
        user_text = str(last.get('content', '')) if isinstance(last, dict) else str(last)
    else:
        user_text = str(data.get('message', ''))
    if not user_text.strip():
        return jsonify({'status': 'error', 'error': 'Mensaje vacío'}), 400
    if _is_greeting(user_text):
        return jsonify({'status': 'success', 'guardrail': 'greeting', 'answer': '¡Hola! Soy tu asistente de golf. ¿En qué puedo ayudarte hoy?'})
    if not _golf_in_domain(user_text):
        return jsonify({'status': 'success', 'guardrail': 'out-of-domain', 'answer': 'Puedo ayudarte solo con temas de golf (historia, reglas R&A/USGA, tours, jugadores, equipamiento). Reformula tu pregunta en ese contexto.'})
    system_prompt = (
        "Eres un asistente de conocimientos sobre golf. Responde SOLO sobre golf: historia, jugadores, tours (PGA, DP World Tour, LIV), "
        "reglas R&A/USGA, equipamiento y términos. Si te piden algo fuera de golf, rechaza cortésmente y sugiere volver al tema. "
        "Respuestas concisas y verificables. Si no sabes, dilo claramente. Evita inventar datos."
    )
    prompt = system_prompt + "\n\nUsuario: " + user_text
    try:
        if _genai_client is not None:
            text = _genai_client_generate(prompt)
            return jsonify({'status': 'success', 'guardrail': 'in-domain', 'answer': text, 'provider': 'google-genai'})
        elif _gemini_model is not None:
            resp = _gemini_model.generate_content(prompt)
            text = getattr(resp, 'text', None) or ''
            return jsonify({'status': 'success', 'guardrail': 'in-domain', 'answer': text, 'provider': 'google-generativeai'})
        else:
            # REST fallback
            text = _gemini_rest_generate(prompt)
            return jsonify({'status': 'success', 'guardrail': 'in-domain', 'answer': text, 'provider': 'gemini-rest'})
    except Exception as e:
        return jsonify({'status': 'error', 'error': f'Fallo del proveedor: {str(e)}'}), 502

if __name__ == '__main__':
    app.run(debug=True, port=5000)



##Para iniciar el Backend
###  "pip install -r backend/requirements.txt


### Correr el backend
###python backend/app.py"

### este para iniciar el back end solito ¨python backend/app.py¨

###Para arrancar el front "npm run dev"