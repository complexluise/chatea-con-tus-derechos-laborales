# ⚖️ Chatea con tus Derechos Laborales

> Chatbot inteligente para consultar el Código Sustantivo del Trabajo de Colombia

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)]()
[![Open Source](https://img.shields.io/badge/Open%20Source-%E2%9D%A4-red.svg)]()

---

## 🌟 ¿Qué es esto?

**Un asistente conversacional que te ayuda a entender tus derechos laborales en Colombia**, basándose en el Código Sustantivo del Trabajo (CST).

Haz preguntas en lenguaje natural y recibe respuestas claras con citas directas a los artículos legales relevantes.

### ⚠️ Importante

**Esta NO es asesoría legal profesional.** Es una herramienta educativa. Para situaciones legales serias, consulta un abogado laboralista. Ver [LEGAL.md](./LEGAL.md) para más detalles.

---

## 🎯 ¿Por qué existe este proyecto?

### El Problema

En Colombia:

- 🏢 **~60% de informalidad laboral** - Millones de trabajadores sin conocer sus derechos
- 📚 **El CST es extenso y complejo** - Difícil de navegar para personas sin formación legal
- 💰 **Acceso limitado a asesoría legal** - Los abogados son costosos, las consultas gratuitas escasas
- ⏰ **Información dispersa** - Buscar en Google da resultados confusos y contradictorios

### La Solución

Un chatbot que:

- ✅ **Responde en lenguaje natural** - Pregunta como hablarías normalmente
- ✅ **Cita fuentes oficiales** - Cada respuesta incluye los artículos del CST
- ✅ **Es gratis y open source** - Código abierto, transparente, mejorable
- ✅ **Disponible 24/7** - Consulta cuando lo necesites

---

## 🚀 Demo Rápida

**Pregunta:** "¿Cuánto deben pagarme de prima este mes?"

**Respuesta del sistema:**

> La prima de servicios equivale a un mes de salario por cada año trabajado. Se paga en dos cuotas: 50% en junio y 50% en diciembre.
>
> Si trabajaste todo el semestre, recibes la mitad de un mes de salario. Si trabajaste menos, se calcula proporcional a los días trabajados.
>
> **Fuentes:**
> - Artículo 306 CST: *"... se pagará a razón de un mes de salario por año y proporcionalmente por fracción..."*

Más ejemplos:
- "Me despidieron sin justa causa, ¿qué me deben pagar?"
- "¿Cuántos días de vacaciones me corresponden?"
- "¿Qué es la subordinación laboral?"

---

## 📸 Screenshots

_[TODO: Agregar screenshots de la interfaz]_

---

## 🏗️ Arquitectura

Este proyecto usa un sistema **RAG (Retrieval-Augmented Generation)** de última generación:

```
┌─────────────┐
│   Usuario   │
│ (Pregunta)  │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│    Normalizador de Query       │
│ (Limpia y mejora la pregunta)  │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│   Retriever Híbrido             │
│  ┌──────────┐  ┌──────────┐    │
│  │   BM25   │  │  Vector  │    │
│  │ (Lexical)│  │(Semántico)│   │
│  └─────┬────┘  └────┬─────┘    │
│        └────────────┘           │
│       (Fusión RRF)              │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│   Sufficiency Checker           │
│ (¿Hay suficiente evidencia?)    │
└────────────┬────────────────────┘
             │
             ├─ NO  → "No tengo suficiente info"
             │
             └─ SÍ  ▼
┌─────────────────────────────────┐
│    Generador (Gemini LLM)       │
│ (Respuesta + Citas)             │
└────────────┬────────────────────┘
             │
             ▼
┌─────────────────────────────────┐
│   Formateador UI                │
│ (Markdown + Fuentes)            │
└────────────┬────────────────────┘
             │
             ▼
       ┌──────────┐
       │  Respuesta│
       │ al Usuario│
       └──────────┘
```

### Stack Tecnológico

- **Framework RAG:** [LangChain](https://langchain.com/) + [LangGraph](https://langchain-ai.github.io/langgraph/)
- **LLM:** [Google Gemini 2.0 Flash](https://ai.google.dev/)
- **Embeddings:** [Jina Embeddings v3](https://jina.ai/embeddings/)
- **Vector Store:** [FAISS](https://github.com/facebookresearch/faiss) (persistente)
- **Lexical Search:** [BM25](https://github.com/dorianbrown/rank_bm25)
- **UI:** [Streamlit](https://streamlit.io/)
- **Testing:** [pytest](https://pytest.org/)
- **Evaluación:** [RAGAS](https://github.com/explodinggradients/ragas)

---

## 📦 Instalación

### Prerrequisitos

- **Python 3.12+**
- **uv** (gestor de paquetes): [Instalación](https://docs.astral.sh/uv/getting-started/installation/)
- **Git**
- **API Keys:**
  - [Google AI Studio](https://makersuite.google.com/app/apikey) (Gemini) - Gratis
  - [Jina AI](https://jina.ai/) (Embeddings) - Gratis hasta 1M tokens/mes
  - [Cohere](https://cohere.com/) (Reranking) - Opcional

### Paso 1: Clonar el Repositorio

```bash
git clone https://github.com/tu-usuario/chatea-con-tus-derechos-laborales.git
cd chatea-con-tus-derechos-laborales
```

### Paso 2: Instalar Dependencias

```bash
# uv creará automáticamente un entorno virtual y instalará dependencias
uv sync
```

### Paso 3: Configurar Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto:

```bash
cp .env.example .env
```

Edita `.env` y agrega tus API keys:

```env
# Requeridas
GOOGLE_API_KEY=tu-google-api-key-aqui
JINA_API_KEY=tu-jina-api-key-aqui

# Opcional (para reranking)
COHERE_API_KEY=tu-cohere-api-key-aqui
```

### Paso 4: Generar Datos e Índices

```bash
# Convertir el CST de Markdown a JSONL
uv run python data_pipeline/markdown_to_jsonl.py

# Crear el índice FAISS (toma ~2-3 minutos)
uv run python data_pipeline/ingest_cst.py
```

### Paso 5: Correr la Aplicación

```bash
uv run streamlit run app/streamlit_app.py
```

Abre tu navegador en `http://localhost:8501` y empieza a preguntar! 🎉

---

## 🧪 Tests

Este proyecto sigue **TDD (Test-Driven Development)** con cobertura completa.

```bash
# Correr todos los tests
uv run pytest

# Con cobertura
uv run pytest --cov=. --cov-report=html

# Solo tests unitarios (rápidos)
uv run pytest tests/ -k "not integration"

# Solo tests de integración (requieren API keys y son más lentos)
uv run pytest tests/test_integration.py
```

---

## 📊 Evaluación y Calidad

El sistema ha sido evaluado rigurosamente con **RAGAS** (métricas estándar para RAG):

```bash
uv run python evals/evaluate_rag.py
```

**Resultados actuales (20 preguntas):**

| Métrica | Score | Estado |
|---------|-------|--------|
| Context Recall | 1.0000 | ✅ Perfecto |
| Faithfulness | 0.9635 | ✅ Muy bueno |
| Answer Relevancy | 0.8155 | ⚠️ Aceptable |

Ver [EVALUATION_REPORT.md](./evals/EVALUATION_REPORT.md) para análisis detallado.

---

## 🎮 Uso

### Interfaz Web (Streamlit)

1. Abre la aplicación (ver instalación arriba)
2. Configura parámetros en la barra lateral (opcional):
   - **Alpha:** Balance entre búsqueda lexical y semántica
   - **k_final:** Número de documentos a recuperar
   - **Modo Estricto:** No responde si no hay suficiente evidencia
3. Escribe tu pregunta en lenguaje natural
4. Revisa la respuesta y las fuentes citadas

### Ejemplos de Preguntas

**Básicas:**
- "¿Qué es un contrato de trabajo?"
- "¿Cuál es la jornada máxima de trabajo?"
- "¿Qué es el salario?"

**Intermedias:**
- "¿Cuánto me deben pagar por trabajar un domingo?"
- "¿Qué pasa si me despiden sin justa causa?"
- "¿Cuándo se paga la prima de servicios?"

**Avanzadas:**
- "¿Qué diferencia hay entre contrato a término fijo e indefinido?"
- "¿Cuáles son las justas causas para terminar un contrato?"
- "¿Cómo se calculan las horas extras nocturnas?"

---

## 🤝 Contribuir

¡Las contribuciones son bienvenidas! Este proyecto busca ser un recurso comunitario para Colombia.

Ver [CONTRIBUTING.md](./CONTRIBUTING.md) para guía detallada.

### Áreas donde Necesitamos Ayuda

- 📝 Mejorar el dataset de evaluación
- 🐛 Reportar respuestas incorrectas
- 🎨 Mejorar la UI/UX
- 📚 Agregar más ejemplos y documentación
- 🌐 Internacionalización (otros países)
- 🔊 Accesibilidad (voz, etc.)

### Proceso Rápido

1. Fork el repo
2. Crea un branch: `git checkout -b feature/mi-mejora`
3. Haz tus cambios (con tests)
4. Commit: `git commit -m "feat: descripción de tu mejora"`
5. Push: `git push origin feature/mi-mejora`
6. Abre un Pull Request

---

## 📋 Roadmap

Ver [PLAN.md](./PLAN.md) para el roadmap completo.

**Próximas funcionalidades:**

- [ ] Sistema de feedback en la UI
- [ ] Soporte para voz (speech-to-text)
- [ ] Bot de WhatsApp
- [ ] Más legislación laboral (decretos, resoluciones)
- [ ] Jurisprudencia de la Corte Suprema
- [ ] Calculadoras (liquidación, cesantías, etc.)
- [ ] Modo multi-idioma (inglés, portugués)

**¿Tienes una idea?** Abre un [Issue](../../issues/new) o [Discusión](../../discussions/new)!

---

## 📚 Documentación

- [ARCHITECTURE.md](./ARCHITECTURE.md) - Arquitectura técnica detallada
- [PLAN.md](./PLAN.md) - Plan de desarrollo (13 fases)
- [LEGAL.md](./LEGAL.md) - Disclaimers legales y limitaciones
- [EVALUATION_REPORT.md](./evals/EVALUATION_REPORT.md) - Análisis de calidad
- [CLAUDE.md](./CLAUDE.md) - Guía para Claude Code
- [CONTRIBUTING.md](./CONTRIBUTING.md) - Cómo contribuir

---

## ⚖️ Legal

- **Licencia:** MIT (ver [LICENSE](./LICENSE))
- **Fuente de datos:** Código Sustantivo del Trabajo de Colombia (MinTrabajo)
- **Disclaimer:** Ver [LEGAL.md](./LEGAL.md) - **NO es asesoría legal profesional**

---

## 🙏 Reconocimientos

- **Ministerio del Trabajo de Colombia** por el CST público
- **LangChain** y **LangGraph** por el framework RAG
- **Google**, **Jina**, **Cohere** por APIs gratuitas
- **Comunidad open source** por las librerías usadas

---

## 📞 Recursos Útiles

### Si Necesitas Ayuda Legal Real

- **MinTrabajo:** [mintrabajo.gov.co](https://www.mintrabajo.gov.co/) | ☎️ 018000 11 20 19
- **Inspecciones de Trabajo:** Gratuitas, busca la de tu ciudad
- **Consultorios Jurídicos:** Gratuitos en universidades
- **Defensoría del Pueblo:** [defensoria.gov.co](https://www.defensoria.gov.co/)

### Si Tus Derechos Son Violados

1. Documenta todo (contratos, recibos de pago, comunicaciones)
2. Contacta la Inspección del Trabajo de tu ciudad
3. Presenta queja formal (no necesitas abogado)
4. Busca asesoría legal gratuita si es necesario

---

## 🌟 ¿Te Gusta el Proyecto?

- ⭐ **Dale una estrella** en GitHub
- 🐦 **Compártelo** con quien lo necesite
- 🤝 **Contribuye** con código, ideas o feedback
- 💬 **Únete** a las [Discusiones](../../discussions)

---

## 📧 Contacto

- **Issues:** [GitHub Issues](../../issues)
- **Discusiones:** [GitHub Discussions](../../discussions)
- **Email:** _[TODO: Agregar email de contacto si aplica]_

---

## 📄 Licencia

Este proyecto está bajo la licencia MIT. Ver [LICENSE](./LICENSE) para más detalles.

```
Copyright (c) 2026 Contributors of Chatea con tus Derechos Laborales

Se concede permiso para usar, copiar, modificar y distribuir este software...
```

---

**Hecho con ❤️ en Colombia 🇨🇴 | Para todos los trabajadores que necesitan conocer sus derechos**
