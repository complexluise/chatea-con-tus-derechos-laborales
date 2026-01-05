"""
Sistema de Memoria Conversacional Limitada.

Este módulo implementa una ventana deslizante que mantiene solo los últimos
N turnos de conversación, optimizando el contexto enviado al LLM y
reduciendo el uso de tokens.
"""

from typing import List, Dict, Literal


class ConversationMemory:
    """
    Gestiona memoria conversacional con ventana deslizante.

    Un "turno" consiste en un par (pregunta usuario, respuesta asistente).
    El mensaje de sistema siempre se preserva.

    Attributes:
        max_turns: Número máximo de turnos a mantener
        messages: Lista de mensajes en formato ChatML
    """

    def __init__(self, max_turns: int = 3):
        """
        Inicializa la memoria conversacional.

        Args:
            max_turns: Número máximo de turnos a mantener (default: 3)
        """
        self.max_turns = max_turns
        self.messages: List[Dict[str, str]] = []

    def add_message(
        self, role: Literal["system", "user", "assistant"], content: str
    ) -> None:
        """
        Agrega un mensaje a la memoria y aplica ventana deslizante.

        Args:
            role: Rol del mensaje ("system", "user", "assistant")
            content: Contenido del mensaje
        """
        # Agregar nuevo mensaje
        self.messages.append({"role": role, "content": content})

        # Aplicar ventana deslizante si no es mensaje de sistema
        if role != "system":
            self._apply_sliding_window()

    def _apply_sliding_window(self) -> None:
        """
        Aplica ventana deslizante para mantener solo los últimos N turnos.

        Preserva siempre el mensaje de sistema (si existe) y descarta
        los mensajes más antiguos cuando se excede max_turns.
        """
        # Separar mensaje de sistema del resto
        system_messages = [m for m in self.messages if m["role"] == "system"]
        conversation_messages = [m for m in self.messages if m["role"] != "system"]

        # Calcular cuántos mensajes mantener (max_turns * 2 = N pares user-assistant)
        max_conversation_messages = self.max_turns * 2

        # Aplicar límite (tomar solo los últimos max_conversation_messages)
        if max_conversation_messages == 0:
            # Si max_turns=0, no mantener ningún mensaje de conversación
            conversation_messages = []
        elif len(conversation_messages) > max_conversation_messages:
            conversation_messages = conversation_messages[-max_conversation_messages:]

        # Reconstruir lista: sistema primero, luego conversación
        self.messages = system_messages + conversation_messages

    def get_messages(self) -> List[Dict[str, str]]:
        """
        Obtiene una copia de los mensajes actuales.

        Returns:
            Lista de mensajes en formato ChatML
        """
        return self.messages.copy()

    def clear(self) -> None:
        """
        Limpia la memoria conversacional, preservando mensaje de sistema.

        Útil para reiniciar la conversación sin perder el contexto del sistema.
        """
        system_messages = [m for m in self.messages if m["role"] == "system"]
        self.messages = system_messages

    def get_turn_count(self) -> int:
        """
        Calcula el número de turnos actuales en la memoria.

        Un turno = 1 mensaje de usuario + 1 mensaje de asistente.

        Returns:
            Número de turnos completos en la memoria
        """
        conversation_messages = [m for m in self.messages if m["role"] != "system"]
        return len(conversation_messages) // 2
