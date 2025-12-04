import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# Configura tu API Key (En Vercel la pondremos en Environment Variables)
# Si lo corres local, pon tu key directa aquí o en un .env
GENAI_API_KEY = os.environ.get("GOOGLE_API_KEY")
genai.configure(api_key=GENAI_API_KEY)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/analizar', methods=['POST'])
def analizar_proyecto():
    data = request.json
    
    # Construimos el Prompt para la IA
    prompt = f"""
    Actúa como un experto en incubación de negocios y propiedad intelectual del TecNM.
    Analiza la siguiente propuesta de proyecto de un estudiante y clasifícalo.
    
    DATOS DEL PROYECTO:
    - Nombre: {data.get('nombre')}
    - Descripción: {data.get('descripcion')}
    - Nivel de Desarrollo: {data.get('nivel')}
    - Validación de Mercado: {data.get('mercado')}
    - Innovación Técnica: {data.get('innovacion')}

    Tu salida debe ser SOLO un objeto JSON (sin markdown) con esta estructura:
    {{
        "puntaje": (número del 1 al 100),
        "categoria": (Elige una: "Incubación Inmediata", "Propiedad Intelectual", "Maduración Necesaria", "Descartado"),
        "analisis": "Breve explicación de por qué lo clasificaste así (máximo 2 frases)",
        "recomendacion_accion": "El siguiente paso concreto para el estudiante (ej: Ir al IMPI, Crear MVP, Pivotear idea)"
    }}
    """

    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        # Limpiamos si la IA pone backticks de markdown
        clean_response = response.text.replace("```json", "").replace("```", "")
        return clean_response, 200, {'Content-Type': 'application/json'}
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)