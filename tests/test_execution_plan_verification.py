"""Tests for Execution Plan Verification Mode."""

import pytest
from security_agent.modes.execution_plan_verification import ExecutionPlanVerificationMode
from security_agent.models.payloads import (
    ExecutionPlanPayload,
    ExecutionStep,
    RiskLevel,
    VerificationStatus,
)


class TestExecutionPlanVerificationMode:
    """Tests for ExecutionPlanVerificationMode handler."""
    
    @pytest.fixture
    def mode_handler(self):
        """Create mode handler with mock context."""
        context = {
            "tools": {},
            "memory": None,
        }
        return ExecutionPlanVerificationMode(context)
    
    def test_low_risk_plan(self, mode_handler):
        """Test processing low-risk execution plan."""
        steps = [
            ExecutionStep(
                step_id="1",
                agent_name="inquiry-agent",
                action="get_balance",
                target_system="billing",
                data_accessed=["balance"],
            ),
        ]
        payload = ExecutionPlanPayload(
            plan_id="PLAN-001",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="balance_inquiry",
            steps=steps,
        )
        
        response = mode_handler.process(payload)
        
        assert response.status == VerificationStatus.APPROVED
        assert response.risk_assessment.risk_level == RiskLevel.LOW
    
    def test_high_risk_action(self, mode_handler):
        """Test plan with high-risk action."""
        steps = [
            ExecutionStep(
                step_id="1",
                agent_name="identity-agent",
                action="sim_swap",
                target_system="provisioning",
            ),
        ]
        payload = ExecutionPlanPayload(
            plan_id="PLAN-002",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="sim_swap",
            steps=steps,
        )
        
        response = mode_handler.process(payload)
        
        assert response.risk_assessment is not None
        assert any("High-risk action" in f for f in response.risk_assessment.risk_factors)
    
    def test_sensitive_data_access(self, mode_handler):
        """Test plan accessing sensitive data."""
        steps = [
            ExecutionStep(
                step_id="1",
                agent_name="billing-agent",
                action="get_payment_info",
                target_system="billing",
                data_accessed=["payment_info", "credit_card"],
            ),
        ]
        payload = ExecutionPlanPayload(
            plan_id="PLAN-003",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="payment_inquiry",
            steps=steps,
        )
        
        response = mode_handler.process(payload)
        
        assert any("Sensitive data" in f for f in response.risk_assessment.risk_factors)
    
    def test_sensitive_data_modification(self, mode_handler):
        """Test plan modifying sensitive data."""
        steps = [
            ExecutionStep(
                step_id="1",
                agent_name="billing-agent",
                action="update_payment",
                target_system="billing",
                data_modified=["credit_card", "bank_account"],
            ),
        ]
        payload = ExecutionPlanPayload(
            plan_id="PLAN-004",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="payment_update",
            steps=steps,
        )
        
        response = mode_handler.process(payload)
        
        assert response.risk_assessment.risk_score > 0.2
    
    def test_multi_system_data_consistency(self, mode_handler):
        """Test plan with multi-system modifications."""
        steps = [
            ExecutionStep(
                step_id="1",
                agent_name="crm-agent",
                action="update_address",
                target_system="salesforce",
                data_modified=["address"],
            ),
            ExecutionStep(
                step_id="2",
                agent_name="billing-agent",
                action="update_billing_address",
                target_system="billing",
                data_modified=["billing_address"],
            ),
        ]
        payload = ExecutionPlanPayload(
            plan_id="PLAN-005",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="address_change",
            steps=steps,
        )
        
        response = mode_handler.process(payload)
        
        # Should flag data consistency concerns
        assert any(
            "multiple systems" in f.lower() or "consistency" in f.lower()
            for f in response.risk_assessment.risk_factors
        )
    
    def test_customer_experience_impact(self, mode_handler):
        """Test plan with customer experience impact."""
        steps = [
            ExecutionStep(
                step_id="1",
                agent_name="service-agent",
                action="service_disconnect",
                target_system="provisioning",
            ),
        ]
        payload = ExecutionPlanPayload(
            plan_id="PLAN-006",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="service_cancellation",
            steps=steps,
        )
        
        response = mode_handler.process(payload)
        
        # Should flag service interruption
        assert any(
            "service" in f.lower() or "interruption" in f.lower()
            for f in response.risk_assessment.risk_factors
        )
    
    def test_cross_system_sensitive_data(self, mode_handler):
        """Test sensitive data accessed across multiple systems."""
        steps = [
            ExecutionStep(
                step_id="1",
                agent_name="crm-agent",
                action="get_customer",
                target_system="salesforce",
                data_accessed=["ssn", "payment_info"],
            ),
            ExecutionStep(
                step_id="2",
                agent_name="billing-agent",
                action="verify_payment",
                target_system="billing",
                data_accessed=["credit_card"],
            ),
            ExecutionStep(
                step_id="3",
                agent_name="service-agent",
                action="provision",
                target_system="provisioning",
                data_accessed=["payment_info"],
            ),
        ]
        payload = ExecutionPlanPayload(
            plan_id="PLAN-007",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="new_service",
            steps=steps,
        )
        
        response = mode_handler.process(payload)
        
        # Should flag cross-system data exposure
        assert response.risk_assessment.risk_score > 0.3
    
    def test_plan_id_in_response(self, mode_handler):
        """Test that plan ID is preserved in response."""
        steps = [
            ExecutionStep(
                step_id="1",
                agent_name="agent",
                action="action",
            ),
        ]
        payload = ExecutionPlanPayload(
            plan_id="PLAN-008",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="inquiry",
            steps=steps,
        )
        
        response = mode_handler.process(payload)
        
        assert response.session_id == "PLAN-008"
    
    def test_empty_plan(self, mode_handler):
        """Test processing empty execution plan."""
        payload = ExecutionPlanPayload(
            plan_id="PLAN-009",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="inquiry",
            steps=[],
        )
        
        response = mode_handler.process(payload)
        
        assert response.status == VerificationStatus.APPROVED
        assert response.risk_assessment.risk_level == RiskLevel.LOW
    
    def test_recommendations_provided(self, mode_handler):
        """Test that recommendations are provided for risks."""
        steps = [
            ExecutionStep(
                step_id="1",
                agent_name="billing-agent",
                action="payment_method_update",
                target_system="billing",
                data_modified=["credit_card"],
            ),
        ]
        payload = ExecutionPlanPayload(
            plan_id="PLAN-010",
            orchestrator_id="ORCH-001",
            customer_id="CUST-001",
            intent="payment_update",
            steps=steps,
        )
        
        response = mode_handler.process(payload)
        
        assert len(response.risk_assessment.recommendations) > 0
