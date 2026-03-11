"""
Script simple para probar el agente de IA sin necesidad de AWS.
Este script usa mocks para demostrar la funcionalidad.
"""

from agent import Agent
from agent.decorator import get_global_registry
from tools import calculator, web_search, file_reader

# Obtener todas las herramientas registradas
registry = get_global_registry()
tools = registry.list_tools()

print("=" * 70)
print("  AGENTE DE IA - WORKSHOP")
print("=" * 70)
print(f"\nHerramientas disponibles: {len(tools)}")
for tool in tools:
    print(f"  - {tool.name}: {tool.description}")

print("\n" + "=" * 70)
print("  PRUEBAS DE HERRAMIENTAS (SIN AWS)")
print("=" * 70)

# Prueba 1: Calculator
print("\n📊 Prueba 1: Calculadora")
print("Pregunta: ¿Cuánto es 25 * 8?")
result = registry.execute("calculator", {"operation": "multiply", "a": 25, "b": 8})
print(f"Resultado: {result}")

# Prueba 2: Web Search
print("\n🔍 Prueba 2: Búsqueda Web")
print("Pregunta: Busca información sobre Python")
result = registry.execute("web_search", {"query": "Python programming", "max_results": 3})
print(f"Resultados encontrados: {len(result)}")
for i, res in enumerate(result, 1):
    print(f"  {i}. {res['title']}")

# Prueba 3: File Reader
print("\n📁 Prueba 3: Lector de Archivos")
print("Pregunta: Lee el archivo README.md")
try:
    result = registry.execute("file_reader", {"file_path": "README.md"})
    print(f"Archivo leído exitosamente. Primeras 200 caracteres:")
    print(f"  {result[:200]}...")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 70)
print("  NOTA: Para usar el agente completo con AWS Bedrock:")
print("=" * 70)
print("""
1. Configura tus credenciales AWS:
   export AWS_REGION=us-east-1
   export AWS_ACCESS_KEY_ID=tu_access_key
   export AWS_SECRET_ACCESS_KEY=tu_secret_key

2. Usa el agente así:
   
   agent = Agent(
       system_prompt="Eres un asistente útil.",
       tools=tools,
       model_id="anthropic.claude-3-sonnet-20240229-v1:0"
   )
   
   respuesta = agent.run("¿Cuánto es 15 * 23?")
   print(respuesta)
""")
