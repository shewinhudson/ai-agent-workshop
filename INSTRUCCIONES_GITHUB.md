# 📤 Cómo Subir tu Proyecto a GitHub

## Método 1: Usando Git desde Terminal (Después de instalar Git)

### 1. Inicializar el repositorio
```powershell
git init
git add .
git commit -m "Initial commit: AI Agent Workshop"
```

### 2. Crear repositorio en GitHub
1. Ve a https://github.com/new
2. Nombre del repositorio: `ai-agent-workshop`
3. Descripción: `AI Agent system with Amazon Bedrock integration`
4. Selecciona "Public" o "Private"
5. NO marques "Initialize with README" (ya tienes uno)
6. Haz clic en "Create repository"

### 3. Conectar y subir
```powershell
git remote add origin https://github.com/TU_USUARIO/ai-agent-workshop.git
git branch -M main
git push -u origin main
```

Reemplaza `TU_USUARIO` con tu nombre de usuario de GitHub.

---

## Método 2: Usando GitHub Desktop (Más Fácil)

### 1. Instalar GitHub Desktop
- Descarga: https://desktop.github.com/
- Instala y abre la aplicación
- Inicia sesión con tu cuenta de GitHub

### 2. Agregar tu proyecto
1. En GitHub Desktop, haz clic en "File" → "Add Local Repository"
2. Selecciona la carpeta de tu proyecto: `C:\Users\hp\Desktop\prjshs`
3. Si dice que no es un repositorio, haz clic en "Create a repository"

### 3. Hacer el primer commit
1. Verás todos los archivos en la lista de cambios
2. En el campo "Summary", escribe: `Initial commit: AI Agent Workshop`
3. Haz clic en "Commit to main"

### 4. Publicar en GitHub
1. Haz clic en "Publish repository"
2. Nombre: `ai-agent-workshop`
3. Descripción: `AI Agent system with Amazon Bedrock integration`
4. Elige si quieres que sea público o privado
5. Haz clic en "Publish Repository"

¡Listo! Tu proyecto estará en GitHub.

---

## Método 3: Subir Manualmente (Sin Git)

### 1. Crear repositorio en GitHub
1. Ve a https://github.com/new
2. Nombre: `ai-agent-workshop`
3. Descripción: `AI Agent system with Amazon Bedrock integration`
4. Selecciona "Public" o "Private"
5. Haz clic en "Create repository"

### 2. Subir archivos
1. En la página del repositorio, haz clic en "uploading an existing file"
2. Arrastra todos los archivos de tu proyecto (excepto los de .gitignore)
3. Escribe un mensaje de commit: `Initial commit`
4. Haz clic en "Commit changes"

**Nota**: Este método es más lento y no mantiene el historial de Git.

---

## 📋 Archivos Importantes a Incluir

✅ Incluir:
- `agent/` (todos los archivos)
- `tools/` (todos los archivos)
- `tests/` (todos los archivos)
- `examples/` (si existe)
- `.kiro/specs/` (especificaciones del proyecto)
- `README.md`
- `requirements.txt`
- `.env.example`
- `.gitignore`
- `demo.py`
- `chat_interactivo.py`
- `mi_agente_simple.py`
- `config.py`

❌ NO incluir:
- `.env` (contiene credenciales)
- `__pycache__/` (archivos compilados)
- `venv/` o `env/` (entorno virtual)
- `.pytest_cache/` (caché de tests)
- `*.pyc` (archivos compilados)

---

## 🔗 Después de Subir

Tu repositorio estará disponible en:
```
https://github.com/TU_USUARIO/ai-agent-workshop
```

Puedes compartir este link para el workshop.

---

## 📸 Captura de Pantalla (evidencia.png)

Para el workshop, necesitas una captura de pantalla mostrando:
1. El agente respondiendo al menos 3 preguntas diferentes
2. Ejecuta: `python demo.py` o `python chat_interactivo.py`
3. Toma una captura de pantalla de la terminal
4. Guárdala como `evidencia.png`
5. Súbela al repositorio

---

## 🆘 Problemas Comunes

### "Git no se reconoce como comando"
- Instala Git desde: https://git-scm.com/download/win
- Reinicia el terminal después de instalar

### "Permission denied (publickey)"
- Usa HTTPS en lugar de SSH
- URL correcta: `https://github.com/TU_USUARIO/ai-agent-workshop.git`

### "Repository not found"
- Verifica que el repositorio existe en GitHub
- Verifica que el nombre de usuario es correcto

---

## ✅ Verificar que Todo Está Bien

Después de subir, verifica en GitHub que tienes:
- ✅ README.md visible en la página principal
- ✅ Carpetas: agent/, tools/, tests/
- ✅ Archivos: requirements.txt, demo.py, config.py
- ✅ .gitignore funcionando (no debe haber __pycache__ ni .env)
