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
```
