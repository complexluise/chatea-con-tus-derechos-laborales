"""
Tests for the context suggestions system.
"""

import pytest

from graph.context_suggestions import (
    detect_topic,
    format_suggestions_prompt,
    get_suggestions,
)


class TestDetectTopic:
    """Tests for topic detection."""

    def test_detect_despido(self):
        """Test detection of dismissal-related questions."""
        assert detect_topic("¿Qué pasa si me despiden sin justa causa?") == "despido"
        assert detect_topic("Me despidieron ayer") == "despido"

    def test_detect_indemnizacion(self):
        """Test detection of compensation questions."""
        assert detect_topic("¿Cuánto me deben de indemnización?") == "indemnización"
        assert detect_topic("Calcular indemnización") == "indemnización"

    def test_detect_liquidacion(self):
        """Test detection of settlement questions."""
        assert detect_topic("¿Cómo calcular mi liquidación?") == "liquidación"
        assert detect_topic("Necesito liquidar a un empleado") == "liquidación"
        assert detect_topic("¿Qué incluye el finiquito?") == "liquidación"

    def test_detect_salario(self):
        """Test detection of salary questions."""
        assert detect_topic("¿Cuál es el salario mínimo?") == "salario"
        assert detect_topic("¿Cuánto me deben pagar?") == "salario"
        assert detect_topic("Mi sueldo es menor al mínimo") == "salario"

    def test_detect_horas_extras(self):
        """Test detection of overtime questions."""
        assert detect_topic("¿Cómo se pagan las horas extras?") == "horas extras"
        assert detect_topic("¿Cuánto vale una hora extra nocturna?") == "horas extras"

    def test_detect_vacaciones(self):
        """Test detection of vacation questions."""
        assert detect_topic("¿Cuántos días de vacaciones tengo?") == "vacaciones"
        assert detect_topic("Vacaciones acumuladas") == "vacaciones"

    def test_detect_cesantias(self):
        """Test detection of severance fund questions."""
        assert detect_topic("¿Qué son las cesantías?") == "cesantías"
        assert detect_topic("Consignación de cesantías") == "cesantías"

    def test_detect_prima(self):
        """Test detection of bonus questions."""
        assert detect_topic("¿Cuándo pagan la prima?") == "prima"
        assert detect_topic("Cálculo de prima de servicios") == "prima"

    def test_detect_contrato(self):
        """Test detection of contract questions."""
        assert detect_topic("¿Qué tipos de contrato existen?") == "contrato"
        assert detect_topic("Diferencia entre contrato fijo e indefinido") == "contrato"

    def test_detect_no_topic(self):
        """Test that no topic is detected for unrelated questions."""
        assert detect_topic("¿Cómo está el clima hoy?") is None
        assert detect_topic("¿Qué es un algoritmo?") is None

    def test_detect_generic_labor_question(self):
        """Test generic labor questions without specific keywords."""
        # These should return None since they don't match specific topics
        result = detect_topic("¿Cuáles son mis derechos laborales?")
        assert result is None


class TestGetSuggestions:
    """Tests for getting context suggestions."""

    def test_get_suggestions_despido(self):
        """Test suggestions for dismissal questions."""
        suggestions = get_suggestions("Me despidieron sin causa")
        assert "Tipo de contrato (término fijo, indefinido, obra/labor)" in suggestions
        assert "Tiempo trabajado en la empresa" in suggestions
        assert "¿Hubo justa causa para el despido?" in suggestions

    def test_get_suggestions_salario(self):
        """Test suggestions for salary questions."""
        suggestions = get_suggestions("¿Cuánto me deben pagar?")
        assert "Tipo de contrato" in suggestions
        assert "Jornada laboral (horas diarias)" in suggestions

    def test_get_suggestions_horas_extras(self):
        """Test suggestions for overtime questions."""
        suggestions = get_suggestions("¿Cómo se calculan las horas extras?")
        assert "Jornada laboral acordada (horas diarias)" in suggestions
        assert "¿Cuántas horas extras trabaja?" in suggestions

    def test_get_suggestions_generic(self):
        """Test generic suggestions when no specific topic is detected."""
        suggestions = get_suggestions("¿Cuáles son mis derechos?")
        assert "Tipo de contrato que tiene" in suggestions
        assert "Tiempo que lleva trabajando" in suggestions
        assert "Contexto específico de su situación" in suggestions

    def test_get_suggestions_returns_list(self):
        """Test that suggestions always returns a list."""
        suggestions = get_suggestions("Cualquier pregunta")
        assert isinstance(suggestions, list)
        assert len(suggestions) > 0


class TestFormatSuggestionsPrompt:
    """Tests for formatting suggestions as a prompt."""

    def test_format_suggestions_prompt(self):
        """Test formatting of suggestions."""
        suggestions = ["Tipo de contrato", "Tiempo trabajado", "Salario"]
        result = format_suggestions_prompt(suggestions)

        assert "Para darte una respuesta más precisa" in result
        assert "• Tipo de contrato" in result
        assert "• Tiempo trabajado" in result
        assert "• Salario" in result

    def test_format_empty_suggestions(self):
        """Test formatting of empty suggestions."""
        result = format_suggestions_prompt([])
        assert result == ""

    def test_format_single_suggestion(self):
        """Test formatting of a single suggestion."""
        suggestions = ["Tipo de contrato"]
        result = format_suggestions_prompt(suggestions)

        assert "Para darte una respuesta más precisa" in result
        assert "• Tipo de contrato" in result
