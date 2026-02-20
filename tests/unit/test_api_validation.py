import pytest
from pydantic import ValidationError
from api.main import TransactionRequest


class TestTransactionRequestValidation:
    def test_valid_request(self):
        req = TransactionRequest(
            transaction_id="txn_1", user_id="user_1",
            merchant_id="m_1", amount=100.0, merchant_category="grocery"
        )
        assert req.amount == 100.0

    def test_missing_required_field(self):
        with pytest.raises(ValidationError):
            TransactionRequest(
                transaction_id="txn_1", user_id="user_1",
                amount=100.0, merchant_category="grocery"
                # missing merchant_id
            )

    def test_negative_amount_rejected(self):
        with pytest.raises(ValidationError):
            TransactionRequest(
                transaction_id="txn_1", user_id="user_1",
                merchant_id="m_1", amount=-50.0, merchant_category="grocery"
            )

    def test_zero_amount_rejected(self):
        with pytest.raises(ValidationError):
            TransactionRequest(
                transaction_id="txn_1", user_id="user_1",
                merchant_id="m_1", amount=0.0, merchant_category="grocery"
            )

    def test_optional_fields_default_none(self):
        req = TransactionRequest(
            transaction_id="txn_1", user_id="user_1",
            merchant_id="m_1", amount=100.0, merchant_category="grocery"
        )
        assert req.timestamp is None
        assert req.location is None
        assert req.device_id is None
