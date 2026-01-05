"""
Sistema de Rate Limiting para protección contra abuso.

Este módulo implementa un rate limiter que restringe el número de consultas
cuando se usan API keys por defecto, protegiendo contra costos excesivos.
"""

from typing import Optional
from core.models import ApiKeys


class RateLimiter:
    """
    Rate limiter que controla el número de queries por sesión.

    El limiter distingue entre:
    - API keys por defecto (None): Aplica límite de queries
    - API keys del usuario: Sin límite

    Attributes:
        max_queries: Número máximo de queries permitidas con keys por defecto
        query_count: Contador actual de queries realizadas
    """

    def __init__(self, max_queries: int = 5):
        """
        Inicializa el rate limiter.

        Args:
            max_queries: Número máximo de queries con API keys por defecto (default: 5)
        """
        self.max_queries = max_queries
        self.query_count = 0

    def is_default_keys(self, api_keys: ApiKeys) -> bool:
        """
        Determina si se están usando API keys por defecto.

        Se consideran keys por defecto cuando ambas (google_api_key y jina_api_key)
        son None. Si el usuario provee al menos una key propia, se considera
        que tiene keys configuradas.

        Args:
            api_keys: Objeto ApiKeys con las credenciales

        Returns:
            True si son keys por defecto (ambas None), False si tiene keys propias
        """
        return api_keys.google_api_key is None and api_keys.jina_api_key is None

    def can_make_query(self, api_keys: ApiKeys) -> bool:
        """
        Verifica si se puede realizar una nueva query.

        Args:
            api_keys: Objeto ApiKeys con las credenciales

        Returns:
            True si puede hacer la query, False si alcanzó el límite
        """
        # Si tiene API keys propias, permitir queries ilimitadas
        if not self.is_default_keys(api_keys):
            return True

        # Con keys por defecto, verificar límite
        return self.query_count < self.max_queries

    def increment(self) -> None:
        """
        Incrementa el contador de queries.

        Este método debe llamarse cada vez que se procesa una query.
        """
        self.query_count += 1

    def reset(self) -> None:
        """
        Reinicia el contador de queries a cero.

        Útil cuando el usuario configura sus propias API keys o inicia nueva sesión.
        """
        self.query_count = 0

    def get_remaining_queries(self, api_keys: ApiKeys) -> Optional[int]:
        """
        Obtiene el número de queries restantes.

        Args:
            api_keys: Objeto ApiKeys con las credenciales

        Returns:
            Número de queries restantes, o None si es ilimitado (tiene keys propias).
            Retorna máximo 0 si ya se excedió el límite.
        """
        # Si tiene API keys propias, ilimitado
        if not self.is_default_keys(api_keys):
            return None

        # Calcular restantes, mínimo 0
        remaining = self.max_queries - self.query_count
        return max(0, remaining)
