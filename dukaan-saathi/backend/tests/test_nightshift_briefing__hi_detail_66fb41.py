import pytest
from app.services.briefing import _hi_detail
from app.util import inr


def test_hi_detail_settle_fail():
    """Test settle_fail case"""
    data = {
        "amount": 5000,
        "failure_reason": "bank down"
    }
    card = {
        "id": "settle_fail",
        "data": data
    }
    
    result = _hi_detail(card)
    expected = f"{inr(data['amount'])} आपके बैंक तक नहीं पहुँचे: {data['failure_reason']}"
    assert result == expected


def test_hi_detail_chargeback():
    """Test chargeback case - deadline passed"""
    data = {
        "amount": 2000,
        "days_left": -5
    }
    card = {
        "id": "chargeback",
        "data": data
    }
    
    result = _hi_detail(card)
    expected = f"{inr(data['amount'])} के सबूत की तारीख {-data['days_left']} दिन पहले निकल चुकी है"
    assert result == expected


def test_hi_detail_chargeback_due():
    """Test chargeback case - deadline not passed"""
    data = {
        "amount": 2000,
        "days_left": 3
    }
    card = {
        "id": "chargeback",
        "data": data
    }
    
    result = _hi_detail(card)
    expected = f"{data['days_left']} दिन में सबूत न भेजा तो {inr(data['amount'])} कट जाएगा"
    assert result == expected


def test_hi_detail_pay_fail():
    """Test pay_fail case"""
    data = {
        "count": 5,
        "pct": 2.5
    }
    card = {
        "id": "pay_fail",
        "data": data
    }
    
    result = _hi_detail(card)
    expected = f"{data['count']} भुगतान विफल हुए ({data['pct']}%)। नेटवर्क/QR जाँचें।"
    assert result == expected


def test_hi_detail_refund():
    """Test refund case"""
    data = {
        "count": 3,
        "pct": 1.2
    }
    card = {
        "id": "refund",
        "data": data
    }
    
    result = _hi_detail(card)
    expected = f"कल {data['count']} रिफंड ({data['pct']}%)"
    assert result == expected


def test_hi_detail_gst_threshold():
    """Test gst_threshold case"""
    data = {
        "annualised_turnover": 500000,
        "registration_threshold": 200000
    }
    card = {
        "id": "gst_threshold",
        "data": data
    }
    
    result = _hi_detail(card)
    expected = f"अनुमानित वार्षिक टर्नओवर {inr(data['annualised_turnover'])}, सीमा {inr(data['registration_threshold'])}"
    assert result == expected


def test_hi_detail_exception_handling():
    """Test that exceptions return None"""
    # Test with invalid data that would cause an exception
    card = {
        "id": "settle_fail",
        "data": None  # This should cause an exception when trying to access .get("amount")
    }
    
    result = _hi_detail(card)
    assert result is None


def test_hi_detail_no_match():
    """Test that unknown card ID returns None"""
    card = {
        "id": "unknown_card",
        "data": {"some": "data"}
    }
    
    result = _hi_detail(card)
    assert result is None