"""
Script de prueba para verificar la conexión con Gemini API
"""
import google.generativeai as genai

# API Key de ABCPet
import os
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")  # definir en el entorno, no en el código

print("=" * 60)
print("PRUEBA DE CONEXIÓN CON GEMINI API")
print("=" * 60)

try:
    # Configurar API
    print(f"\n1. Configurando API con key: {GEMINI_API_KEY[:10]}...")
    genai.configure(api_key=GEMINI_API_KEY)
    
    # Configuración del modelo
    print("\n2. Creando modelo Gemini 2.0 Flash...")
    generation_config = {
        "temperature": 0.7,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 2048,
    }
    
    model = genai.GenerativeModel(
        model_name="gemini-2.0-flash-exp",
        generation_config=generation_config
    )
    
    # Enviar mensaje de prueba
    print("\n3. Enviando mensaje de prueba...")
    response = model.generate_content("Di 'Hola, funciono correctamente!' en español")
    
    print("\n4. Respuesta recibida:")
    print("-" * 60)
    print(response.text)
    print("-" * 60)
    
    print("\n✅ PRUEBA EXITOSA - Gemini API funciona correctamente")
    
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    print(f"\nTipo de error: {type(e).__name__}")
    import traceback
    print("\nTraceback completo:")
    traceback.print_exc()

print("\n" + "=" * 60)
