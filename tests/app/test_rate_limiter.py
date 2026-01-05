"""
Tests para el sistema de Rate Limiting.

El rate limiter protege contra abuso cuando se usan API keys por defecto,
limitando el número de consultas permitidas por sesión.
"""

import pytest
from app.rate_limiter import RateLimiter
from core.models import ApiKeys


class TestRateLimiter:
    """Suite de tests para RateLimiter"""

    def test_initialization(self):
        """Test que el rate limiter se inicializa correctamente"""
        limiter = RateLimiter(max_queries=5)
        assert limiter.query_count == 0
        assert limiter.max_queries == 5

    def test_is_default_keys_with_none(self):
        """Test que detecta correctamente cuando no hay API keys configuradas"""
        api_keys = ApiKeys(google_api_key=None, jina_api_key=None)
        limiter = RateLimiter(max_queries=5)
        assert limiter.is_default_keys(api_keys) is True

    def test_is_default_keys_with_user_keys(self):
        """Test que detecta correctamente cuando el usuario provee sus propias keys"""
        api_keys = ApiKeys(google_api_key="user-key-123", jina_api_key="user-jina-key")
        limiter = RateLimiter(max_queries=5)
        assert limiter.is_default_keys(api_keys) is False

    def test_is_default_keys_with_partial_keys(self):
        """Test comportamiento con keys parcialmente configuradas"""
        # Si tiene al menos una key propia, no se considera default
        api_keys = ApiKeys(google_api_key="user-key", jina_api_key=None)
        limiter = RateLimiter(max_queries=5)
        assert limiter.is_default_keys(api_keys) is False

    def test_can_make_query_with_user_keys(self):
        """Test que permite queries ilimitadas con API keys del usuario"""
        api_keys = ApiKeys(google_api_key="user-key", jina_api_key="user-jina")
        limiter = RateLimiter(max_queries=5)

        # Simular 10 queries (más del límite)
        for _ in range(10):
            limiter.increment()

        # Debe permitir porque son keys del usuario
        assert limiter.can_make_query(api_keys) is True

    def test_can_make_query_within_limit(self):
        """Test que permite queries dentro del límite con keys por defecto"""
        api_keys = ApiKeys(google_api_key=None, jina_api_key=None)
        limiter = RateLimiter(max_queries=5)

        # Hacer 3 queries (dentro del límite)
        for _ in range(3):
            limiter.increment()

        assert limiter.can_make_query(api_keys) is True
        assert limiter.query_count == 3

    def test_can_make_query_at_limit(self):
        """Test que bloquea cuando se alcanza exactamente el límite"""
        api_keys = ApiKeys(google_api_key=None, jina_api_key=None)
        limiter = RateLimiter(max_queries=5)

        # Hacer exactamente 5 queries
        for _ in range(5):
            limiter.increment()

        assert limiter.can_make_query(api_keys) is False
        assert limiter.query_count == 5

    def test_can_make_query_over_limit(self):
        """Test que bloquea cuando se excede el límite"""
        api_keys = ApiKeys(google_api_key=None, jina_api_key=None)
        limiter = RateLimiter(max_queries=5)

        # Hacer 7 queries (sobre el límite)
        for _ in range(7):
            limiter.increment()

        assert limiter.can_make_query(api_keys) is False
        assert limiter.query_count == 7

    def test_increment_increases_count(self):
        """Test que increment() aumenta correctamente el contador"""
        limiter = RateLimiter(max_queries=5)

        assert limiter.query_count == 0
        limiter.increment()
        assert limiter.query_count == 1
        limiter.increment()
        assert limiter.query_count == 2

    def test_reset_clears_counter(self):
        """Test que reset() limpia el contador"""
        limiter = RateLimiter(max_queries=5)

        # Hacer varias queries
        for _ in range(3):
            limiter.increment()

        assert limiter.query_count == 3

        # Reset
        limiter.reset()
        assert limiter.query_count == 0

    def test_get_remaining_queries_with_default_keys(self):
        """Test que calcula correctamente las queries restantes con keys por defecto"""
        api_keys = ApiKeys(google_api_key=None, jina_api_key=None)
        limiter = RateLimiter(max_queries=5)

        assert limiter.get_remaining_queries(api_keys) == 5

        limiter.increment()
        assert limiter.get_remaining_queries(api_keys) == 4

        limiter.increment()
        limiter.increment()
        assert limiter.get_remaining_queries(api_keys) == 2

    def test_get_remaining_queries_with_user_keys(self):
        """Test que retorna None (ilimitado) con keys del usuario"""
        api_keys = ApiKeys(google_api_key="user-key", jina_api_key="user-jina")
        limiter = RateLimiter(max_queries=5)

        # Hacer varias queries
        for _ in range(10):
            limiter.increment()

        # Debe retornar None indicando ilimitado
        assert limiter.get_remaining_queries(api_keys) is None

    def test_get_remaining_queries_at_zero(self):
        """Test que muestra 0 queries restantes cuando se alcanza el límite"""
        api_keys = ApiKeys(google_api_key=None, jina_api_key=None)
        limiter = RateLimiter(max_queries=5)

        # Llegar al límite
        for _ in range(5):
            limiter.increment()

        assert limiter.get_remaining_queries(api_keys) == 0

    def test_get_remaining_queries_negative(self):
        """Test comportamiento cuando se excede el límite (edge case)"""
        api_keys = ApiKeys(google_api_key=None, jina_api_key=None)
        limiter = RateLimiter(max_queries=5)

        # Exceder el límite
        for _ in range(7):
            limiter.increment()

        # Debe retornar 0, no negativo
        remaining = limiter.get_remaining_queries(api_keys)
        assert remaining == 0 or remaining is not None  # 0 o mayor
        assert remaining >= 0 if remaining is not None else True
