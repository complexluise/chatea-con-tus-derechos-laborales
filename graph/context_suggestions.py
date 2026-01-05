"""
Sistema de Sugerencias de Contexto para mejorar la precisión de las respuestas.

Este módulo ayuda a los usuarios a proporcionar información adicional relevante
basándose en el tema de su pregunta.
"""

from typing import List

# Mapeo de temas a preguntas guiadas
TOPIC_SUGGESTIONS = {
    "despido": [
        "Tipo de contrato (término fijo, indefinido, obra/labor)",
        "Tiempo trabajado en la empresa",
        "¿Hubo justa causa para el despido?",
        "¿Recibió preaviso por escrito?",
    ],
    "indemnización": [
        "Tipo de contrato que tenía",
        "Cuánto tiempo trabajó",
        "Motivo de la terminación del contrato",
        "Salario mensual actual",
    ],
    "liquidación": [
        "Tipo de contrato",
        "Fecha de inicio y fin del contrato",
        "Salario mensual",
        "¿Tiene vacaciones pendientes?",
    ],
    "salario": [
        "Tipo de contrato",
        "Jornada laboral (horas diarias)",
        "¿Trabaja horas extras?",
        "¿Trabajo nocturno o dominical?",
    ],
    "horas extras": [
        "Jornada laboral acordada (horas diarias)",
        "¿Cuántas horas extras trabaja?",
        "¿Son horas diurnas o nocturnas?",
        "¿Hay trabajo en domingos o festivos?",
    ],
    "vacaciones": [
        "Tiempo trabajado",
        "¿Cuándo fueron sus últimas vacaciones?",
        "¿Tiene vacaciones acumuladas?",
    ],
    "cesantías": [
        "Fecha de inicio del contrato",
        "Salario mensual promedio",
        "¿Cuándo fue la última consignación?",
    ],
    "prima": [
        "Semestre al que se refiere (junio o diciembre)",
        "Salario mensual",
        "Tiempo trabajado en el periodo",
    ],
    "contrato": [
        "¿Qué tipo de contrato desea consultar?",
        "¿Está firmado o es verbal?",
        "¿Cuál es la duración?",
    ],
    "licencia": [
        "Tipo de licencia (maternidad, paternidad, luto, etc.)",
        "Tiempo que lleva trabajando",
        "Tipo de contrato",
    ],
    "renuncia": [
        "Tipo de contrato actual",
        "Tiempo trabajado",
        "¿Ya presentó carta de renuncia?",
        "¿Cuándo planea renunciar?",
    ],
}


def detect_topic(question: str) -> str | None:
    """
    Detecta el tema principal de una pregunta basándose en palabras clave.

    Args:
        question: La pregunta del usuario

    Returns:
        El tema detectado o None si no se encuentra coincidencia
    """
    question_lower = question.lower()

    # Temas compuestos primero (más específicos)
    if "hora" in question_lower and "extra" in question_lower:
        return "horas extras"

    # Despido y sus variantes
    if any(word in question_lower for word in ["despido", "despiden", "despidieron", "despedir"]):
        return "despido"

    # Liquidación y finiquito
    if any(word in question_lower for word in ["liquidación", "liquidacion", "finiquito", "liquidar"]):
        return "liquidación"

    # Salario y sus variantes
    if any(word in question_lower for word in ["salario", "sueldo", "pago", "pagar", "remuneración", "remuneracion"]):
        return "salario"

    # Indemnización
    if any(word in question_lower for word in ["indemnización", "indemnizacion"]):
        return "indemnización"

    # Buscar coincidencias de temas exactos
    for topic in TOPIC_SUGGESTIONS.keys():
        if topic in question_lower:
            return topic

    # Temas adicionales con sinónimos
    if any(word in question_lower for word in ["terminar", "terminación", "terminacion"]):
        return "despido"

    return None


def get_suggestions(question: str) -> List[str]:
    """
    Obtiene sugerencias de contexto basadas en el tema de la pregunta.

    Args:
        question: La pregunta del usuario

    Returns:
        Lista de sugerencias de contexto relevantes
    """
    topic = detect_topic(question)

    if topic and topic in TOPIC_SUGGESTIONS:
        return TOPIC_SUGGESTIONS[topic]

    # Sugerencias genéricas si no se detecta un tema específico
    return [
        "Tipo de contrato que tiene",
        "Tiempo que lleva trabajando",
        "Contexto específico de su situación",
    ]


def format_suggestions_prompt(suggestions: List[str]) -> str:
    """
    Formatea las sugerencias como prompt para el usuario.

    Args:
        suggestions: Lista de sugerencias

    Returns:
        Texto formateado con las sugerencias
    """
    if not suggestions:
        return ""

    prompt = "Para darte una respuesta más precisa, me ayudaría saber:\n"
    for suggestion in suggestions:
        prompt += f"• {suggestion}\n"

    return prompt.strip()
