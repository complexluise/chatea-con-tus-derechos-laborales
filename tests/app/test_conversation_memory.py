"""
Tests para el sistema de Memoria Conversacional Limitada.

El sistema mantiene solo los últimos N turnos de conversación para
optimizar el contexto del LLM y evitar tokens excesivos.
"""

import pytest
from app.conversation_memory import ConversationMemory


class TestConversationMemory:
    """Suite de tests para ConversationMemory"""

    def test_initialization(self):
        """Test que la memoria se inicializa correctamente"""
        memory = ConversationMemory(max_turns=3)
        assert memory.max_turns == 3
        assert len(memory.messages) == 0

    def test_add_system_message(self):
        """Test que se puede agregar mensaje de sistema"""
        memory = ConversationMemory(max_turns=3)
        memory.add_message("system", "Eres un asistente sobre el CST de Colombia.")

        assert len(memory.messages) == 1
        assert memory.messages[0]["role"] == "system"
        assert "CST" in memory.messages[0]["content"]

    def test_add_user_message(self):
        """Test que se puede agregar mensaje de usuario"""
        memory = ConversationMemory(max_turns=3)
        memory.add_message("user", "¿Qué es un contrato indefinido?")

        assert len(memory.messages) == 1
        assert memory.messages[0]["role"] == "user"

    def test_add_assistant_message(self):
        """Test que se puede agregar mensaje del asistente"""
        memory = ConversationMemory(max_turns=3)
        memory.add_message("assistant", "Un contrato indefinido es...")

        assert len(memory.messages) == 1
        assert memory.messages[0]["role"] == "assistant"

    def test_conversation_within_limit(self):
        """Test que memoria mantiene mensajes dentro del límite"""
        memory = ConversationMemory(max_turns=3)

        # Agregar mensaje de sistema
        memory.add_message("system", "Sistema")

        # Agregar 2 turnos (4 mensajes)
        memory.add_message("user", "Pregunta 1")
        memory.add_message("assistant", "Respuesta 1")
        memory.add_message("user", "Pregunta 2")
        memory.add_message("assistant", "Respuesta 2")

        # Total: 1 sistema + 4 mensajes = 5
        assert len(memory.messages) == 5

    def test_conversation_at_limit(self):
        """Test que memoria mantiene exactamente el límite"""
        memory = ConversationMemory(max_turns=3)

        memory.add_message("system", "Sistema")

        # Agregar exactamente 3 turnos (6 mensajes)
        for i in range(3):
            memory.add_message("user", f"Pregunta {i+1}")
            memory.add_message("assistant", f"Respuesta {i+1}")

        # Total: 1 sistema + 6 mensajes = 7
        assert len(memory.messages) == 7

    def test_conversation_over_limit_removes_oldest(self):
        """Test que memoria descarta mensajes más antiguos al exceder el límite"""
        memory = ConversationMemory(max_turns=3)

        memory.add_message("system", "Sistema")

        # Agregar 5 turnos (más del límite de 3)
        for i in range(5):
            memory.add_message("user", f"Pregunta {i+1}")
            memory.add_message("assistant", f"Respuesta {i+1}")

        # Debe mantener: 1 sistema + 6 mensajes (últimos 3 turnos)
        assert len(memory.messages) == 7

        # Verificar que se mantienen los últimos mensajes
        user_messages = [m for m in memory.messages if m["role"] == "user"]
        assert "Pregunta 3" in user_messages[0]["content"]
        assert "Pregunta 4" in user_messages[1]["content"]
        assert "Pregunta 5" in user_messages[2]["content"]

    def test_system_message_always_preserved(self):
        """Test que mensaje de sistema nunca se descarta"""
        memory = ConversationMemory(max_turns=2)

        memory.add_message("system", "Sistema IMPORTANTE")

        # Agregar muchos turnos
        for i in range(10):
            memory.add_message("user", f"Pregunta {i+1}")
            memory.add_message("assistant", f"Respuesta {i+1}")

        # Sistema debe seguir estando
        assert memory.messages[0]["role"] == "system"
        assert "IMPORTANTE" in memory.messages[0]["content"]

    def test_get_messages_returns_copy(self):
        """Test que get_messages() retorna una copia, no la lista original"""
        memory = ConversationMemory(max_turns=3)
        memory.add_message("user", "Hola")

        messages = memory.get_messages()
        messages.append({"role": "user", "content": "Modificación"})

        # La memoria original no debe cambiar
        assert len(memory.messages) == 1

    def test_get_messages_for_llm_format(self):
        """Test que los mensajes están en formato correcto para LLM"""
        memory = ConversationMemory(max_turns=3)

        memory.add_message("system", "Sistema")
        memory.add_message("user", "Pregunta")
        memory.add_message("assistant", "Respuesta")

        messages = memory.get_messages()

        # Verificar formato
        assert all("role" in m and "content" in m for m in messages)
        assert messages[0]["role"] == "system"
        assert messages[1]["role"] == "user"
        assert messages[2]["role"] == "assistant"

    def test_clear_removes_all_except_system(self):
        """Test que clear() borra todos los mensajes excepto el de sistema"""
        memory = ConversationMemory(max_turns=3)

        memory.add_message("system", "Sistema")
        memory.add_message("user", "Pregunta 1")
        memory.add_message("assistant", "Respuesta 1")
        memory.add_message("user", "Pregunta 2")
        memory.add_message("assistant", "Respuesta 2")

        memory.clear()

        # Solo debe quedar el mensaje de sistema
        assert len(memory.messages) == 1
        assert memory.messages[0]["role"] == "system"

    def test_clear_without_system_message(self):
        """Test que clear() funciona incluso sin mensaje de sistema"""
        memory = ConversationMemory(max_turns=3)

        memory.add_message("user", "Pregunta")
        memory.add_message("assistant", "Respuesta")

        memory.clear()
        assert len(memory.messages) == 0

    def test_turn_count_calculation(self):
        """Test que el conteo de turnos es correcto"""
        memory = ConversationMemory(max_turns=3)

        memory.add_message("system", "Sistema")
        assert memory.get_turn_count() == 0

        memory.add_message("user", "P1")
        memory.add_message("assistant", "R1")
        assert memory.get_turn_count() == 1

        memory.add_message("user", "P2")
        memory.add_message("assistant", "R2")
        assert memory.get_turn_count() == 2

    def test_sliding_window_preserves_order(self):
        """Test que la ventana deslizante mantiene el orden cronológico"""
        memory = ConversationMemory(max_turns=2)

        memory.add_message("system", "Sistema")

        for i in range(5):
            memory.add_message("user", f"P{i+1}")
            memory.add_message("assistant", f"R{i+1}")

        messages = memory.get_messages()

        # Verificar orden cronológico (los más recientes al final)
        user_messages = [m["content"] for m in messages if m["role"] == "user"]
        assert user_messages == ["P4", "P5"]

    def test_max_turns_zero_keeps_only_system(self):
        """Test que max_turns=0 solo mantiene mensaje de sistema"""
        memory = ConversationMemory(max_turns=0)

        memory.add_message("system", "Sistema")
        memory.add_message("user", "Pregunta")
        memory.add_message("assistant", "Respuesta")

        # Solo debe quedar el sistema
        assert len(memory.messages) == 1
        assert memory.messages[0]["role"] == "system"

    def test_max_turns_one_keeps_last_turn(self):
        """Test que max_turns=1 mantiene solo el último turno"""
        memory = ConversationMemory(max_turns=1)

        memory.add_message("system", "Sistema")
        memory.add_message("user", "P1")
        memory.add_message("assistant", "R1")
        memory.add_message("user", "P2")
        memory.add_message("assistant", "R2")

        # 1 sistema + 2 mensajes (último turno)
        assert len(memory.messages) == 3
        assert "P2" in memory.messages[1]["content"]
