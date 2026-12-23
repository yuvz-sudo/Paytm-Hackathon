import pytest
from unittest.mock import patch, MagicMock

from app.agent.agent import _decide
from app.agent.tools import Ctx
from app.models import Merchant
from sqlalchemy.orm import Session


def test_decide_reject_no_actions(db):
    """Test rejecting when no actions are provided"""
    # Setup
    merchant = db.query(Merchant).first()
    ctx = Ctx(db=db, merchant=merchant)
    
    # Test
    result = _decide(ctx, [], False, "en")
    
    # Assert
    assert result == "Okay, I won't send it."


def test_decide_approve_all_success(db):
    """Test approving all actions successfully"""
    # Setup
    merchant = db.query(Merchant).first()
    ctx = Ctx(db=db, merchant=merchant)
    
    # Mock the actions.approve to return success
    with patch('app.agent.agent.actions.approve') as mock_approve:
        mock_approve.return_value = {"ok": True}
        
        # Test
        result = _decide(ctx, [1, 2], True, "en")
        
        # Assert
        expected = "Approved (2). Open Approvals → Ready to send and tap “Open in WhatsApp” to send it from your number."
        assert result == expected


def test_decide_approve_some_success_some_fail(db):
    """Test approving some actions successfully and some failing"""
    # Setup
    merchant = db.query(Merchant).first()
    ctx = Ctx(db=db, merchant=merchant)
    
    # Mock the actions.approve to return mixed results
    with patch('app.agent.agent.actions.approve') as mock_approve:
        mock_approve.side_effect = [
            {"ok": True},  # First action succeeds
            {"ok": False, "error": "Insufficient stock"}  # Second action fails
        ]
        
        # Test
        result = _decide(ctx, [1, 2], True, "en")
        
        # Assert
        expected = "1 done, but 1 could not be completed (Insufficient stock)."
        assert result == expected


def test_decide_approve_all_fail(db):
    """Test approving all actions but they all fail"""
    # Setup
    merchant = db.query(Merchant).first()
    ctx = Ctx(db=db, merchant=merchant)
    
    # Mock the actions.approve to return failure for all
    with patch('app.agent.agent.actions.approve') as mock_approve:
        mock_approve.return_value = {"ok": False, "error": "Insufficient stock"}
        
        # Test
        result = _decide(ctx, [1, 2], True, "en")
        
        # Assert
        expected = "I couldn't complete that: Insufficient stock."
        assert result == expected


def test_decide_approve_with_hindi_language(db):
    """Test approving actions with Hindi language"""
    # Setup
    merchant = db.query(Merchant).first()
    ctx = Ctx(db=db, merchant=merchant)
    
    # Mock the actions.approve to return success
    with patch('app.agent.agent.actions.approve') as mock_approve:
        mock_approve.return_value = {"ok": True}
        
        # Test
        result = _decide(ctx, [1], True, "hi")
        
        # Assert
        expected = "मंज़ूर (1)। मंज़ूरी → भेजने के लिए तैयार में “Open in WhatsApp” दबाकर अपने नंबर से भेजें।"
        assert result == expected