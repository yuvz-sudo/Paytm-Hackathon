import pytest
from sqlalchemy.orm import Session

from app.models import Merchant
from app.services.marketing import create
from tests.conftest import H


def test_create_invalid_audience(db: Session):
    """Test that create returns error for invalid audience"""
    m = db.get(Merchant, 1)
    result = create(db, m, "test occasion", audience="invalid_audience")
    assert result["ok"] is False
    assert result["error"] == "invalid_audience"


def test_create_invalid_discount_type(db: Session):
    """Test that create returns error for invalid discount type"""
    m = db.get(Merchant, 1)
    result = create(db, m, "test occasion", discount_pct="not_a_number")
    assert result["ok"] is False
    assert result["error"] == "invalid_discount"


def test_create_invalid_discount_value(db: Session):
    """Test that create returns error for negative discount"""
    m = db.get(Merchant, 1)
    result = create(db, m, "test occasion", discount_pct=-5)
    assert result["ok"] is False
    assert result["error"] == "invalid_discount"


def test_create_invalid_valid_days(db: Session):
    """Test that create handles invalid valid_days properly"""
    m = db.get(Merchant, 1)
    # Test with invalid type
    result = create(db, m, "test occasion", valid_days="not_a_number")
    assert result["ok"] is False
    assert result["error"] == "invalid_discount"

    # Test with negative value
    result = create(db, m, "test occasion", valid_days=-5)
    assert result["ok"] is True  # Should be clamped to 1
    assert result["campaign"]["valid_days"] == 1

    # Test with too large value
    result = create(db, m, "test occasion", valid_days=35)
    assert result["ok"] is True  # Should be clamped to 30
    assert result["campaign"]["valid_days"] == 30