"""Tests for data models."""

import pytest
from security_agent.models.payloads import (
    IntentVerificationPayload,
    ExecutionPlanPayload,
    ExecutionStep,
    RiskAssessmentResponse,
    VerificationResponse,
    RiskLevel,
    VerificationStatus,
)


class TestIntentVerificationPayload:
    """Tests for IntentVerificationPayload model."""
    
    def test_complete_payload(self):
        """Test complete payload detection."""
        payload = IntentVerificationPayload(
            customer_id="CUST-001",
            sms_otp_verified=True,
            customer_intent="plan_upgrade",
        )
        assert payload.is_complete() is True
        assert payload.get_missing_fields() == []
    
    def test_incomplete_payload(self):
        """Test incomplete payload detection."""
        payload = IntentVerificationPayload(
            customer_id="CUST-001",
        )
        assert payload.is_complete() is False
        missing = payload.get_missing_fields()
        assert "sms_otp_verified" in missing
        assert "customer_intent" in missing
    
    def test_missing_customer_id(self):
        """Test missing customer ID detection."""
        payload = IntentVerificationPayload(
            sms_otp_verified=True,
            customer_intent="plan_upgrade",
        )
        assert "customer_id" in payload.get_missing_fields()
    
    def test_optional_fields(self):
        """Test optional fields don't affect completeness."""
        payload = IntentVerificationPayload(
            customer_id="CUST-001",
            sms_otp_verified=True,
            customer_intent="plan_upgrade",
            # suburb and address are optional
        )
        assert payload.is_complete() is True


class TestExecutionStep:
    """Tests for ExecutionStep model."""
    
    def test_step_creation(self):
        """Test execution step creation."""
        step = ExecutionStep(
            step_id="1",
            agent_name="billing-agent",
            action="get_balance",
            target_system="billing",
            data_accessed=["balance", "due_date"],
        )
        assert step.step_id == "1"
        assert step.agent_name == "billing-agent"
        assert step.data_accessed == ["balance", "due_date"]
    
    def test_step_with_modifications(self):
        """Test step with data modifications."""
        step = ExecutionStep(
            step_id="2",
            agent_name="crm-agent",
            action="update_address",
            target_system="salesforce",
            data_modified=["address", "suburb"],
        )
        assert step.data_modified == ["address", "suburb"]


class TestExecutionPlanPayload:
    """Tests for ExecutionPlanPayload model."""
    
    def test_plan_creation(self):
        """Test execution plan creation."""
        steps = [
            ExecutionStep(step_id="1", agent_name="agent1", action="action1"),
            ExecutionStep(step_id="2", agent_name="agent2", action="action2"),
        ]
        plan = ExecutionPlanPayload(
            plan_id="PLAN-001",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="service_upgrade",
            steps=steps,
        )
        assert plan.plan_id == "PLAN-001"
        assert len(plan.steps) == 2


class TestRiskAssessmentResponse:
    """Tests for RiskAssessmentResponse model."""
    
    def test_risk_assessment_creation(self):
        """Test risk assessment creation."""
        assessment = RiskAssessmentResponse(
            risk_level=RiskLevel.MEDIUM,
            risk_score=0.45,
            risk_factors=["Factor 1", "Factor 2"],
            recommendations=["Recommendation 1"],
        )
        assert assessment.risk_level == RiskLevel.MEDIUM
        assert assessment.risk_score == 0.45
        assert len(assessment.risk_factors) == 2


class TestVerificationResponse:
    """Tests for VerificationResponse model."""
    
    def test_approved_response(self):
        """Test approved verification response."""
        response = VerificationResponse(
            status=VerificationStatus.APPROVED,
            message="Verification successful",
            session_id="SESSION-001",
        )
        assert response.status == VerificationStatus.APPROVED
    
    def test_pending_info_response(self):
        """Test pending info response."""
        response = VerificationResponse(
            status=VerificationStatus.PENDING_INFO,
            missing_fields=["customer_id", "otp_verified"],
            message="Additional information required",
        )
        assert response.status == VerificationStatus.PENDING_INFO
        assert len(response.missing_fields) == 2
