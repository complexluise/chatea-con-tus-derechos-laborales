"""
Nodo de Scope Check - Guardrails de Dominio.

Este nodo verifica si la pregunta del usuario está relacionada con el
Código Sustantivo del Trabajo de Colombia. Filtra preguntas fuera de scope
antes del retrieval, protegiendo contra uso inadecuado y costos innecesarios.
"""

from graph.state import RagState
from core.models import ApiKeys
from langchain_google_genai import ChatGoogleGenerativeAI


def get_llm(api_keys: ApiKeys = None) -> ChatGoogleGenerativeAI:
    """
    Obtiene una instancia del LLM para clasificación.

    Args:
        api_keys: Credenciales de API (opcional, usa variables de entorno por defecto)

    Returns:
        Instancia de ChatGoogleGenerativeAI configurada
    """
    import os

    api_key = api_keys.google_api_key if api_keys else os.getenv("GOOGLE_API_KEY")

    return ChatGoogleGenerativeAI(
        model="gemini-2.0-flash-exp",
        api_key=api_key,
        temperature=0,  # Determinístico para clasificación
    )


SCOPE_CHECK_PROMPT = """Eres un clasificador que determina si una pregunta está relacionada con el Código Sustantivo del Trabajo de Colombia (CST).

El CST regula las relaciones laborales en Colombia, incluyendo:
- Contratos de trabajo (indefinidos, fijos, obra/labor, prestación de servicios)
- Jornadas laborales y descansos
- Salarios, prestaciones sociales (prima, cesantías, vacaciones)
- Despidos, terminación de contratos, indemnizaciones
- Derechos y obligaciones de empleadores y trabajadores
- Seguridad social laboral
- Sindicatos y negociación colectiva

Pregunta del usuario: "{question}"

Responde ÚNICAMENTE con una de estas palabras:
- IN_SCOPE: Si la pregunta está relacionada con derecho laboral colombiano
- OUT_OF_SCOPE: Si la pregunta NO está relacionada con temas laborales

Respuesta:"""

OUT_OF_SCOPE_MESSAGE = """Esta pregunta está fuera del alcance del CST (Código Sustantivo del Trabajo).

Te puedo ayudar con temas laborales como:
• **Contratos:** Tipos, duración, modificaciones
• **Despidos:** Justa causa, indemnizaciones, procedimientos
• **Liquidaciones:** Cesantías, primas, vacaciones
• **Jornadas:** Horas extras, trabajo nocturno, descansos
• **Salarios:** Mínimo, prestaciones, deducciones
• **Derechos:** Maternidad, estabilidad laboral, incapacidades

Por favor, reformula tu pregunta sobre alguno de estos temas."""


def check_scope(state: RagState) -> RagState:
    """
    Verifica si la pregunta está dentro del scope del CST.

    Este nodo actúa como guardrail, bloqueando preguntas que claramente
    no están relacionadas con derecho laboral colombiano.

    Estrategia "fail open": En caso de ambigüedad o error, permite la pregunta
    para evitar falsos negativos que bloqueen usuarios legítimos.

    Args:
        state: Estado actual del grafo con la pregunta normalizada

    Returns:
        Estado actualizado con is_in_scope y scope_message
    """
    question = state["normalized_question"]

    try:
        # Obtener LLM
        llm = get_llm()

        # Generar prompt
        prompt = SCOPE_CHECK_PROMPT.format(question=question)

        # Invocar LLM para clasificación
        response = llm.invoke(prompt)
        classification = response.content.strip().upper()

        # Determinar si está in scope
        if "OUT_OF_SCOPE" in classification:
            return {
                **state,
                "is_in_scope": False,
                "scope_message": OUT_OF_SCOPE_MESSAGE,
            }
        else:
            # IN_SCOPE o respuesta ambigua → fail open
            return {
                **state,
                "is_in_scope": True,
                "scope_message": None,
            }

    except Exception as e:
        # En caso de error, fail open para no bloquear usuarios legítimos
        print(
            f"Warning: Scope check failed with error: {e}. Allowing query (fail open)."
        )
        return {
            **state,
            "is_in_scope": True,
            "scope_message": None,
        }
