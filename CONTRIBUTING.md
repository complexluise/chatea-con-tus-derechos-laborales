# 🤝 Guía de Contribución

¡Gracias por tu interés en contribuir a **Chatea con tus Derechos Laborales**! Este proyecto busca democratizar el acceso a información legal laboral en Colombia, y tu ayuda es fundamental.

---

## 📋 Tabla de Contenidos

- [Código de Conducta](#código-de-conducta)
- [¿Cómo Puedo Contribuir?](#cómo-puedo-contribuir)
- [Configuración del Entorno](#configuración-del-entorno)
- [Proceso de Desarrollo](#proceso-de-desarrollo)
- [Estándares de Código](#estándares-de-código)
- [Pull Requests](#pull-requests)
- [Reportar Bugs](#reportar-bugs)
- [Sugerir Features](#sugerir-features)
- [Áreas Prioritarias](#áreas-prioritarias)

---

## 📜 Código de Conducta

Este proyecto sigue un [Código de Conducta](./CODE_OF_CONDUCT.md). Al participar, te comprometes a mantener un ambiente respetuoso, inclusivo y colaborativo.

---

## 🎯 ¿Cómo Puedo Contribuir?

Hay muchas formas de ayudar, ¡no solo código!

### Para No-Programadores

- 📝 **Mejorar Documentación** - Corregir typos, aclarar instrucciones
- 🐛 **Reportar Respuestas Incorrectas** - Si el sistema da info errónea
- 💡 **Sugerir Preguntas** - Para el dataset de evaluación
- 🌐 **Traducción** - Ayudar con i18n (inglés, etc.)
- 🎨 **UI/UX** - Sugerencias de diseño y accesibilidad
- 📢 **Difusión** - Compartir el proyecto con quien lo necesite

### Para Programadores

- 🔧 **Mejorar el Sistema RAG** - Optimizar retrievers, prompts
- 🧪 **Agregar Tests** - Aumentar cobertura
- 📊 **Análisis de Evaluaciones** - Mejorar métricas RAGAS
- 🚀 **Nuevas Features** - Ver [Roadmap](./PLAN.md)
- 🐳 **DevOps** - CI/CD, Docker, deployment
- 🔍 **Code Review** - Revisar PRs de otros

### Para Abogados/Expertos Legales

- ⚖️ **Validación Legal** - Revisar respuestas del sistema
- 📚 **Mejorar Dataset** - Agregar casos complejos
- 🎓 **Educación** - Crear contenido explicativo del CST
- 🔗 **Enlaces Útiles** - Recursos oficiales adicionales

---

## 🛠️ Configuración del Entorno

### Prerrequisitos

- Python 3.12+
- uv (gestor de paquetes)
- Git
- API Keys (Google Gemini, Jina)

### Paso 1: Fork y Clone

```bash
# Fork el repo en GitHub primero, luego:
git clone https://github.com/TU-USUARIO/chatea-con-tus-derechos-laborales.git
cd chatea-con-tus-derechos-laborales

# Agrega el repo original como upstream
git remote add upstream https://github.com/REPO-ORIGINAL/chatea-con-tus-derechos-laborales.git
```

### Paso 2: Instalar Dependencias

```bash
uv sync
```

### Paso 3: Configurar Variables de Entorno

```bash
cp .env.example .env
# Edita .env con tus API keys
```

### Paso 4: Generar Índices

```bash
uv run python data_pipeline/markdown_to_jsonl.py
uv run python data_pipeline/ingest_cst.py
```

### Paso 5: Verificar Instalación

```bash
# Correr tests
uv run pytest

# Correr la app
uv run streamlit run app/streamlit_app.py
```

---

## 🔄 Proceso de Desarrollo

Seguimos un flujo de trabajo basado en **TDD (Test-Driven Development)** y **Git Flow simplificado**.

### 1. Mantén tu Fork Actualizado

```bash
git checkout main
git fetch upstream
git merge upstream/main
git push origin main
```

### 2. Crea una Rama

```bash
# Usa prefijos descriptivos:
# - feat/ para nuevas funcionalidades
# - fix/ para correcciones de bugs
# - docs/ para documentación
# - test/ para tests
# - refactor/ para refactoring

git checkout -b feat/mi-nueva-funcionalidad
```

### 3. Desarrollo con TDD

**Ciclo Red-Green-Refactor:**

1. **Red:** Escribe un test que falle
   ```bash
   uv run pytest tests/test_mi_feature.py
   # Debe fallar (rojo)
   ```

2. **Green:** Implementa el código mínimo para pasar el test
   ```bash
   # Implementa la funcionalidad
   uv run pytest tests/test_mi_feature.py
   # Debe pasar (verde)
   ```

3. **Refactor:** Limpia y mejora el código
   ```bash
   # Refactoriza manteniendo tests verdes
   uv run pytest  # Todo debe pasar
   ```

### 4. Commits Semánticos en Español

Usamos [Conventional Commits](https://www.conventionalcommits.org/) en español:

```bash
git commit -m "feat(retrieval): agregar reranking con Cohere"
git commit -m "fix(ui): corregir visualización de citas en móvil"
git commit -m "docs(readme): actualizar instrucciones de instalación"
git commit -m "test(integration): agregar test para flujo completo"
```

**Prefijos permitidos:**
- `feat:` Nueva funcionalidad
- `fix:` Corrección de bug
- `docs:` Cambios en documentación
- `test:` Agregar o corregir tests
- `refactor:` Refactoring sin cambiar funcionalidad
- `perf:` Mejoras de performance
- `style:` Formato, espacios (no afecta código)
- `chore:` Mantenimiento, dependencias
- `build:` Sistema de build, dependencias
- `ci:` CI/CD
- `revert:` Revertir commit anterior

### 5. Push y Pull Request

```bash
git push origin feat/mi-nueva-funcionalidad
```

Luego abre un PR en GitHub usando el template.

---

## 📏 Estándares de Código

### Filosofía

- **TDD First:** Test primero, luego código
- **KISS:** Keep It Simple, Stupid
- **DRY:** Don't Repeat Yourself
- **Pydantic:** Para validación de datos
- **Type Hints:** Siempre que sea posible

### Python Style

```python
# Imports organizados
from typing import List, Optional
from pydantic import BaseModel

# Type hints en funciones
def retrieve_documents(query: str, k: int = 5) -> List[RetrievalHit]:
    """
    Recupera documentos relevantes para la query.

    Args:
        query: Pregunta del usuario
        k: Número de documentos a recuperar

    Returns:
        Lista de hits ordenados por relevancia
    """
    # Implementación...
    pass

# Pydantic para datos
class DocumentChunk(BaseModel):
    id: str
    articulo: str
    texto: str

    model_config = {"frozen": True}  # Inmutable
```

### Tests

```python
# tests/test_mi_feature.py
import pytest
from mi_modulo import mi_funcion

def test_mi_funcion_caso_basico():
    """Debe retornar el resultado esperado en caso básico."""
    # Arrange
    entrada = "valor"

    # Act
    resultado = mi_funcion(entrada)

    # Assert
    assert resultado == "esperado"

def test_mi_funcion_caso_edge():
    """Debe manejar casos edge correctamente."""
    with pytest.raises(ValueError):
        mi_funcion(None)
```

### Docstrings

Usamos estilo Google:

```python
def funcion_compleja(param1: str, param2: int, opcional: bool = False) -> dict:
    """
    Descripción breve de lo que hace.

    Descripción más detallada si es necesario, explicando el contexto
    o comportamiento no obvio.

    Args:
        param1: Descripción del parámetro 1
        param2: Descripción del parámetro 2
        opcional: Descripción del parámetro opcional

    Returns:
        Diccionario con estructura {
            "clave1": valor1,
            "clave2": valor2
        }

    Raises:
        ValueError: Si param2 es negativo
        RuntimeError: Si la operación falla

    Example:
        >>> funcion_compleja("test", 42)
        {"clave1": "test", "clave2": 42}
    """
    pass
```

---

## 🔀 Pull Requests

### Antes de Enviar

- [ ] ✅ Todos los tests pasan: `uv run pytest`
- [ ] 📝 Agregaste tests para tu código nuevo
- [ ] 📚 Actualizaste documentación si es necesario
- [ ] 🔍 Code review personal (¿hay algo que simplificar?)
- [ ] 📋 Seguiste los estándares de código
- [ ] 💬 Commits semánticos en español
- [ ] 🔄 Tu rama está actualizada con main

### Template de PR

Al crear el PR, completa el template automático con:

1. **Descripción:** ¿Qué cambia y por qué?
2. **Tipo de Cambio:** Feature, Bug Fix, Docs, etc.
3. **Testing:** Cómo probaste tus cambios
4. **Screenshots:** Si hay cambios visuales
5. **Checklist:** Marca items completados

### Proceso de Review

1. Mantenedor revisa el PR (puede tomar 1-3 días)
2. Si hay feedback, actualiza tu branch
3. Una vez aprobado, el mantenedor hace merge
4. ¡Celebra! 🎉 Tu contribución está en main

---

## 🐛 Reportar Bugs

¿Encontraste un bug? Ayúdanos a corregirlo:

### Usa el Template de Issue

1. Ve a [Issues](../../issues/new/choose)
2. Selecciona "🐛 Bug Report"
3. Completa el template:
   - Descripción del bug
   - Pasos para reproducir
   - Comportamiento esperado vs actual
   - Screenshots si aplica
   - Información del sistema (OS, Python version)

### Para Respuestas Incorrectas

Si el sistema dio información legal incorrecta:

1. Usa el template "❌ Respuesta Incorrecta"
2. Incluye:
   - La pregunta exacta
   - La respuesta que dio el sistema
   - Por qué es incorrecta
   - La respuesta correcta (con artículos del CST)

---

## 💡 Sugerir Features

¿Tienes una idea genial? ¡Compártela!

### Antes de Proponer

1. Revisa [Issues existentes](../../issues) para evitar duplicados
2. Revisa el [Roadmap](./PLAN.md) - ¿ya está planeado?
3. Piensa en casos de uso reales

### Template de Feature Request

1. Ve a [Issues](../../issues/new/choose)
2. Selecciona "✨ Feature Request"
3. Describe:
   - **Problema:** ¿Qué necesidad resuelve?
   - **Solución propuesta:** ¿Cómo lo resolverías?
   - **Alternativas:** ¿Consideraste otras opciones?
   - **Contexto:** ¿Por qué es importante?

---

## 🎯 Áreas Prioritarias

¿No sabes por dónde empezar? Estas áreas necesitan ayuda:

### Alta Prioridad

1. **Mejorar Precisión de Respuestas**
   - Optimizar prompts de generación
   - Ajustar parámetros de retrieval
   - Agregar casos al dataset de evaluación

2. **Corregir Context Precision**
   - La métrica RAGAS falla actualmente
   - Ver [EVALUATION_REPORT.md](./evals/EVALUATION_REPORT.md)

3. **Feedback System**
   - Implementar botones 👍/👎 en UI
   - Sistema para capturar feedback

### Media Prioridad

4. **Mejorar Cobertura de Tests**
   - Agregar tests para casos edge
   - Tests de integración más exhaustivos

5. **Documentación de Casos de Uso**
   - Ejemplos reales de preguntas
   - Videos tutoriales
   - FAQs más completas

6. **Accesibilidad**
   - Soporte para lectores de pantalla
   - Modo de alto contraste
   - Versión móvil optimizada

### Baja Prioridad

7. **Internacionalización**
   - Traducción a inglés
   - Adaptación para otros países (México, Argentina, etc.)

8. **Features Avanzadas**
   - Bot de WhatsApp
   - API REST
   - Soporte para voz

---

## 🤔 ¿Preguntas?

Si tienes dudas sobre cómo contribuir:

- 💬 Abre una [Discusión](../../discussions)
- 📧 Contacta a los mantenedores
- 📖 Lee la [documentación](./README.md)

---

## 🙏 Reconocimiento

Todos los contribuidores serán reconocidos en:
- README.md (sección de contribuidores)
- Releases notes
- Commits (Co-Authored-By)

¡Tu aporte, por pequeño que sea, hace la diferencia! 🇨🇴

---

**Gracias por ayudar a hacer la información legal más accesible en Colombia. ❤️**
