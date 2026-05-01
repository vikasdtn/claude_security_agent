"""Tests for Intent Verification Mode."""

import pytest
from security_agent.modes.intent_verification import IntentVerificationMode
from security_agent.models.payloads import (
    IntentVerificationPayload,
    RiskLevel,
    VerificationStatus,
)


class TestIntentVerificationMode:
    """Tests for IntentVerificationMode handler."""
    
    @pytest.fixture
    def mode_handler(self):
        """Create mode handler with mock context."""
        context = {
            "tools": {},
            "memory": None,
        }
        return IntentVerificationMode(context)
    
    def test_complete_low_risk_payload(self, mode_handler):
        """Test processing complete low-risk payload."""
        payload = IntentVerificationPayload(
            customer_id="CUST-001",
            sms_otp_verified=True,
            suburb="Sydney",
            address="123 Main St",
            customer_intent="balance_inquiry",
            session_id="SESSION-001",
        )
        
        response = mode_handler.process(payload)
        
        assert response.status == VerificationStatus.APPROVED
        assert response.risk_assessment is not None
        assert response.risk_assessment.risk_level == RiskLevel.LOW
    
    def test_incomplete_payload(self, mode_handler):
        """Test processing incomplete payload."""
        payload = IntentVerificationPayload(
            customer_id="CUST-001",
            session_id="SESSION-002",
        )
        
        response = mode_handler.process(payload)
        
        assert response.status == VerificationStatus.PENDING_INFO
        assert response.missing_fields is not None
        assert "sms_otp_verified" in response.missing_fields
        assert "customer_intent" in response.missing_fields
    
    def test_high_risk_intent_without_otp(self, mode_handler):
        """Test high-risk intent without OTP verification."""
        payload = IntentVerificationPayload(
            customer_id="CUST-001",
            sms_otp_verified=False,
            customer_intent="sim_swap",
            session_id="SESSION-003",
        )
        
        response = mode_handler.process(payload)
        
        assert response.status in [
            VerificationStatus.REJECTED,
            VerificationStatus.REQUIRES_REVIEW,
        ]
        assert response.risk_assessment.risk_level in [
            RiskLevel.HIGH,
            RiskLevel.CRITICAL,
        ]
    
    def test_high_risk_intent_with_otp(self, mode_handler):
        """Test high-risk intent with OTP verification."""
        payload = IntentVerificationPayload(
            customer_id="CUST-001",
            sms_otp_verified=True,
            suburb="Sydney",
            address="123 Main St",
            customer_intent="account_closure",
            session_id="SESSION-004",
        )
        
        response = mode_handler.process(payload)
        
        # Should still flag as requiring review due to high-risk intent
        assert response.risk_assessment is not None
        assert "High-risk intent" in str(response.risk_assessment.risk_factors)
    
    def test_missing_address_increases_risk(self, mode_handler):
        """Test that missing address increases risk score."""
        payload_with_address = IntentVerificationPayload(
            customer_id="CUST-001",
            sms_otp_verified=True,
            suburb="Sydney",
            address="123 Main St",
            customer_intent="balance_inquiry",
            session_id="SESSION-005",
        )
        
        payload_without_address = IntentVerificationPayload(
            customer_id="CUST-001",
            sms_otp_verified=True,
            customer_intent="balance_inquiry",
            session_id="SESSION-006",
        )
        
        response_with = mode_handler.process(payload_with_address)
        response_without = mode_handler.process(payload_without_address)
        
        assert response_without.risk_assessment.risk_score > response_with.risk_assessment.risk_score
    
    def test_risk_level_calculation(self, mode_handler):
        """Test risk level calculation thresholds."""
        # Test LOW risk
        assert mode_handler._calculate_risk_level(0.2) == RiskLevel.LOW
        
        # Test MEDIUM risk
        assert mode_handler._calculate_risk_level(0.35) == RiskLevel.MEDIUM
        
        # Test HIGH risk
        assert mode_handler._calculate_risk_level(0.55) == RiskLevel.HIGH
        
        # Test CRITICAL risk
        assert mode_handler._calculate_risk_level(0.75) == RiskLevel.CRITICAL
    
    def test_session_id_preserved(self, mode_handler):
        """Test that session ID is preserved in response."""
        payload = IntentVerificationPayload(
            customer_id="CUST-001",
            sms_otp_verified=True,
            customer_intent="balance_inquiry",
            session_id="SESSION-007",
        )
        
        response = mode_handler.process(payload)
        
        assert response.session_id == "SESSION-007"
