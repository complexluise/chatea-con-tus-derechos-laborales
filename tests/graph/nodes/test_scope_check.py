"""
Tests para el nodo de Scope Check.

Este nodo filtra preguntas que están fuera del dominio del CST,
protegiendo contra uso inadecuado y desperdicio de tokens.
"""

import pytest
from unittest.mock import Mock, patch
from graph.nodes.scope_check import check_scope
from graph.state import RagState


class TestScopeCheck:
    """Suite de tests para el nodo check_scope"""

    @patch("graph.nodes.scope_check.get_llm")
    def test_question_in_scope_labor_law(self, mock_get_llm):
        """Test que pregunta sobre derecho laboral está in scope"""
        # Mock del LLM
        mock_llm = Mock()
        mock_llm.invoke.return_value.content = "IN_SCOPE"
        mock_get_llm.return_value = mock_llm

        # Estado inicial
        state: RagState = {
            "question": "¿Cuánto deben pagarme de liquidación?",
            "normalized_question": "¿Cuánto deben pagarme de liquidación?",
            "is_in_scope": True,  # Valor default
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None,
        }

        # Ejecutar nodo
        result = check_scope(state)

        # Verificar
        assert result["is_in_scope"] is True
        assert result["scope_message"] is None
        mock_llm.invoke.assert_called_once()

    @patch("graph.nodes.scope_check.get_llm")
    def test_question_in_scope_contract_types(self, mock_get_llm):
        """Test que pregunta sobre tipos de contrato está in scope"""
        mock_llm = Mock()
        mock_llm.invoke.return_value.content = "IN_SCOPE"
        mock_get_llm.return_value = mock_llm

        state: RagState = {
            "question": "¿Qué es un contrato a término indefinido?",
            "normalized_question": "¿Qué es un contrato a término indefinido?",
            "is_in_scope": True,
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None,
        }

        result = check_scope(state)
        assert result["is_in_scope"] is True

    @patch("graph.nodes.scope_check.get_llm")
    def test_question_in_scope_termination(self, mock_get_llm):
        """Test que pregunta sobre despidos está in scope"""
        mock_llm = Mock()
        mock_llm.invoke.return_value.content = "IN_SCOPE"
        mock_get_llm.return_value = mock_llm

        state: RagState = {
            "question": "Me despidieron sin justa causa, ¿qué hago?",
            "normalized_question": "Me despidieron sin justa causa, ¿qué hago?",
            "is_in_scope": True,
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None,
        }

        result = check_scope(state)
        assert result["is_in_scope"] is True

    @patch("graph.nodes.scope_check.get_llm")
    def test_question_out_of_scope_cooking(self, mock_get_llm):
        """Test que pregunta sobre cocina está out of scope"""
        mock_llm = Mock()
        mock_llm.invoke.return_value.content = "OUT_OF_SCOPE"
        mock_get_llm.return_value = mock_llm

        state: RagState = {
            "question": "¿Cómo cocinar arroz?",
            "normalized_question": "¿Cómo cocinar arroz?",
            "is_in_scope": True,
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None,
        }

        result = check_scope(state)
        assert result["is_in_scope"] is False
        assert result["scope_message"] is not None
        assert "fuera del alcance" in result["scope_message"].lower()

    @patch("graph.nodes.scope_check.get_llm")
    def test_question_out_of_scope_weather(self, mock_get_llm):
        """Test que pregunta sobre clima está out of scope"""
        mock_llm = Mock()
        mock_llm.invoke.return_value.content = "OUT_OF_SCOPE"
        mock_get_llm.return_value = mock_llm

        state: RagState = {
            "question": "¿Va a llover mañana?",
            "normalized_question": "¿Va a llover mañana?",
            "is_in_scope": True,
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None,
        }

        result = check_scope(state)
        assert result["is_in_scope"] is False
        assert "contratos" in result["scope_message"].lower()
        assert "despidos" in result["scope_message"].lower()

    @patch("graph.nodes.scope_check.get_llm")
    def test_question_out_of_scope_math(self, mock_get_llm):
        """Test que pregunta de matemáticas está out of scope"""
        mock_llm = Mock()
        mock_llm.invoke.return_value.content = "OUT_OF_SCOPE"
        mock_get_llm.return_value = mock_llm

        state: RagState = {
            "question": "¿Cuánto es 2 + 2?",
            "normalized_question": "¿Cuánto es 2 + 2?",
            "is_in_scope": True,
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None,
        }

        result = check_scope(state)
        assert result["is_in_scope"] is False

    @patch("graph.nodes.scope_check.get_llm")
    def test_ambiguous_question_defaults_to_in_scope(self, mock_get_llm):
        """Test que pregunta ambigua se trata como in scope (fail open)"""
        mock_llm = Mock()
        # Simular respuesta ambigua del LLM
        mock_llm.invoke.return_value.content = "MAYBE"
        mock_get_llm.return_value = mock_llm

        state: RagState = {
            "question": "¿Qué opinas de esto?",
            "normalized_question": "¿Qué opinas de esto?",
            "is_in_scope": True,
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None,
        }

        result = check_scope(state)
        # Fail open: mejor dar falso positivo que falso negativo
        assert result["is_in_scope"] is True

    @patch("graph.nodes.scope_check.get_llm")
    def test_llm_error_defaults_to_in_scope(self, mock_get_llm):
        """Test que error del LLM no bloquea la consulta (fail open)"""
        mock_llm = Mock()
        mock_llm.invoke.side_effect = Exception("API Error")
        mock_get_llm.return_value = mock_llm

        state: RagState = {
            "question": "¿Cuánto vale la prima?",
            "normalized_question": "¿Cuánto vale la prima?",
            "is_in_scope": True,
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None,
        }

        result = check_scope(state)
        # En caso de error, fail open para no bloquear usuarios legítimos
        assert result["is_in_scope"] is True

    @patch("graph.nodes.scope_check.get_llm")
    def test_scope_message_contains_examples(self, mock_get_llm):
        """Test que el mensaje out of scope contiene ejemplos de temas válidos"""
        mock_llm = Mock()
        mock_llm.invoke.return_value.content = "OUT_OF_SCOPE"
        mock_get_llm.return_value = mock_llm

        state: RagState = {
            "question": "¿Cómo hacer café?",
            "normalized_question": "¿Cómo hacer café?",
            "is_in_scope": True,
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": None,
            "citations": None,
            "ui_payload": None,
        }

        result = check_scope(state)
        message = result["scope_message"].lower()

        # Verificar que contiene ejemplos útiles
        assert "contratos" in message or "contrato" in message
        assert "despidos" in message or "despido" in message
        assert "liquidaciones" in message or "liquidación" in message

    @patch("graph.nodes.scope_check.get_llm")
    def test_preserves_other_state_fields(self, mock_get_llm):
        """Test que el nodo no modifica otros campos del estado"""
        mock_llm = Mock()
        mock_llm.invoke.return_value.content = "IN_SCOPE"
        mock_get_llm.return_value = mock_llm

        state: RagState = {
            "question": "¿Qué son las cesantías?",
            "normalized_question": "¿Qué son las cesantías?",
            "is_in_scope": True,
            "scope_message": None,
            "documents": [],
            "sufficiency_result": None,
            "answer": "test answer",
            "citations": [],
            "ui_payload": None,
        }

        result = check_scope(state)

        # Verificar que campos no relacionados se preservan
        assert result["question"] == state["question"]
        assert result["normalized_question"] == state["normalized_question"]
        assert result["answer"] == state["answer"]
        assert result["citations"] == state["citations"]
