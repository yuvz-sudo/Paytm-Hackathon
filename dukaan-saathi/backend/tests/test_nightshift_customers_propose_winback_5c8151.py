from app.services import customers
from tests.conftest import H


def test_propose_winback_invalid_discount_type(db):
    """Test that propose_winback returns error for invalid discount type"""
    merchant = db.get(customers.Merchant, 1)
    result = customers.propose_winback(db, merchant, discount_pct="invalid")
    assert result["ok"] is False
    assert result["error"] == "invalid_discount"


def test_propose_winback_invalid_discount_value(db):
    """Test that propose_winback returns error for invalid discount value"""
    merchant = db.get(customers.Merchant, 1)
    result = customers.propose_winback(db, merchant, discount_pct=0)
    assert result["ok"] is False
    assert result["error"] == "invalid_discount"


def test_propose_winback_invalid_hour_type(db):
    """Test that propose_winback returns error for invalid hour type"""
    merchant = db.get(customers.Merchant, 1)
    result = customers.propose_winback(db, merchant, send_hour="invalid")
    assert result["ok"] is False
    assert result["error"] == "invalid_hour"


def test_propose_winback_invalid_hour_value(db):
    """Test that propose_winback returns error for invalid hour value"""
    merchant = db.get(customers.Merchant, 1)
    result = customers.propose_winback(db, merchant, send_hour=25)
    assert result["ok"] is False
    assert result["error"] == "invalid_hour"


def test_propose_winback_no_lapsed_customers(db):
    """Test that propose_winback returns error when no lapsed customers exist"""
    merchant = db.get(customers.Merchant, 1)
    # Mock the summary to return empty lapsed list
    from unittest.mock import patch
    with patch('app.services.customers.summary') as mock_summary:
        mock_summary.return_value = {"lapsed": []}
        result = customers.propose_winback(db, merchant)
        assert result["ok"] is False
        assert result["error"] == "no_lapsed_customers"