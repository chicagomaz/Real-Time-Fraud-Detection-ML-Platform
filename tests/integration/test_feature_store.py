import pytest
from feature_store.online_store import RedisOnlineStore


class TestOnlineStore:
    @pytest.fixture
    def store(self):
        return RedisOnlineStore()

    def test_set_and_get_features(self, store):
        features = {"avg_amount": 150.0, "total_transactions": 42}
        store.set_features("user", "test_user_1", features, ttl=60)

        result = store.get_features("user", "test_user_1")
        assert result["avg_amount"] == 150.0
        assert result["total_transactions"] == 42

    def test_get_nonexistent_features(self, store):
        result = store.get_features("user", "nonexistent_user")
        assert result == {}

    def test_health_check(self, store):
        assert store.health_check() is True
