"""
Chat interactivo con el agente de IA.
Puedes hacer preguntas y el agente usará las herramientas disponibles.
"""

from agent.decorator import get_global_registry
from tools import calculator, web_search, file_reader

# Obtener herramientas
registry = get_global_registry()
tools = registry.list_tools()

print("=" * 70)
print("  🤖 CHAT INTERACTIVO CON AGENTE DE IA")
print("=" * 70)
print(f"\nHerramientas disponibles:")
for tool in tools:
    print(f"  ✓ {tool.name}")

print("\n" + "=" * 70)
print("  EJEMPLOS DE PREGUNTAS QUE PUEDES HACER:")
print("=" * 70)
print("""
📊 CALCULADORA:
  - ¿Cuánto es 25 * 8?
  - Calcula 100 / 4
  - Suma 456 y 789

🔍 BÚSQUEDA WEB:
  - Busca información sobre Python
  - Dame 5 resultados sobre machine learning
  - Busca tutoriales de AWS

📁 ARCHIVOS:
  - Lee el archivo README.md
  - ¿Qué contiene requirements.txt?
  - Muestra el contenido de demo.py
""")

print("=" * 70)
print("  MODO INTERACTIVO (sin AWS - solo herramientas directas)")
print("=" * 70)
print("Escribe 'salir' para terminar\n")

while True:
    try:
        pregunta = input("🤔 Tu pregunta: ").strip()
        
        if not pregunta:
            continue
            
        if pregunta.lower() in ['salir', 'exit', 'quit']:
            print("\n👋 ¡Hasta luego!")
            break
        
        # Detectar qué herramienta usar basándose en palabras clave
        pregunta_lower = pregunta.lower()
        
        # Calculadora
        if any(word in pregunta_lower for word in ['calcula', 'cuánto', 'suma', 'resta', 'multiplica', 'divide', '+', '-', '*', '/']):
            print("\n🤖 Usando herramienta: calculator")
            
            # Intentar extraer números y operación
            import re
            numbers = re.findall(r'\d+', pregunta)
            
            if len(numbers) >= 2:
                a, b = int(numbers[0]), int(numbers[1])
                
                # Detectar operación
                if any(op in pregunta_lower for op in ['suma', 'más', '+']):
                    op = 'add'
                elif any(op in pregunta_lower for op in ['resta', 'menos', '-']):
                    op = 'subtract'
                elif any(op in pregunta_lower for op in ['multiplica', 'por', '*', 'x']):
                    op = 'multiply'
                elif any(op in pregunta_lower for op in ['divide', 'dividido', '/']):
                    op = 'divide'
                else:
                    op = 'add'  # default
                
                result = registry.execute("calculator", {"operation": op, "a": a, "b": b})
                print(f"✅ Respuesta: El resultado es {result}\n")
            else:
                print("❌ No pude identificar los números. Intenta con: '¿Cuánto es 25 * 8?'\n")
        
        # Búsqueda web
        elif any(word in pregunta_lower for word in ['busca', 'buscar', 'encuentra', 'información', 'resultados']):
            print("\n🤖 Usando herramienta: web_search")
            
            # Extraer query (simplificado)
            query = pregunta.replace('busca', '').replace('información sobre', '').replace('sobre', '').strip()
            
            # Extraer número de resultados si se especifica
            import re
            num_match = re.search(r'(\d+)\s*resultados?', pregunta_lower)
            max_results = int(num_match.group(1)) if num_match else 5
            
            result = registry.execute("web_search", {"query": query, "max_results": max_results})
            print(f"✅ Encontré {len(result)} resultados:")
            for i, res in enumerate(result, 1):
                print(f"  {i}. {res['title']}")
                print(f"     {res['url']}\n")
        
        # Lector de archivos
        elif any(word in pregunta_lower for word in ['lee', 'leer', 'archivo', 'muestra', 'contenido']):
            print("\n🤖 Usando herramienta: file_reader")
            
            # Intentar extraer nombre de archivo
            import re
            file_match = re.search(r'[\w\-\.]+\.(py|txt|md|json|yml|yaml)', pregunta)
            
            if file_match:
                file_path = file_match.group(0)
                try:
                    result = registry.execute("file_reader", {"file_path": file_path})
                    print(f"✅ Contenido de {file_path}:")
                    print(f"   (Primeras 300 caracteres)")
                    print(f"   {result[:300]}...\n")
                except Exception as e:
                    print(f"❌ Error: {e}\n")
            else:
                print("❌ No pude identificar el archivo. Intenta con: 'Lee el archivo README.md'\n")
        
        else:
            print("\n❌ No pude identificar qué herramienta usar.")
            print("   Intenta con palabras clave como: calcula, busca, lee\n")
    
    except KeyboardInterrupt:
        print("\n\n👋 ¡Hasta luego!")
        break
    except Exception as e:
        print(f"\n❌ Error: {e}\n")

print("\n" + "=" * 70)
print("  NOTA: Este es un modo simplificado.")
print("  Para usar el agente completo con AWS Bedrock, ejecuta: python demo.py")
print("=" * 70)
