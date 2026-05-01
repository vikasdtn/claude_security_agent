"""Pytest configuration and fixtures."""

import pytest
from unittest.mock import MagicMock, patch


@pytest.fixture
def mock_bedrock_model():
    """Mock Bedrock model for testing."""
    with patch("strands.models.bedrock.BedrockModel") as mock:
        mock_instance = MagicMock()
        mock_instance.return_value = "Mock LLM response"
        mock.return_value = mock_instance
        yield mock


@pytest.fixture
def mock_agent():
    """Mock Strands Agent for testing."""
    with patch("strands.Agent") as mock:
        mock_instance = MagicMock()
        mock_instance.return_value = "Mock agent response"
        mock.return_value = mock_instance
        yield mock


@pytest.fixture
def sample_intent_payload():
    """Sample intent verification payload."""
    return {
        "mode": "intent_verification",
        "customer_id": "CUST-12345",
        "sms_otp_verified": True,
        "suburb": "Sydney",
        "address": "123 Main St",
        "customer_intent": "plan_upgrade",
        "session_id": "SESSION-001",
        "timestamp": "2025-03-05T10:00:00Z",
    }


@pytest.fixture
def sample_incomplete_payload():
    """Sample incomplete intent payload."""
    return {
        "mode": "intent_verification",
        "customer_id": "CUST-12345",
        "session_id": "SESSION-002",
    }


@pytest.fixture
def sample_execution_plan_payload():
    """Sample execution plan verification payload."""
    return {
        "mode": "execution_plan_verification",
        "plan_id": "PLAN-001",
        "orchestrator_id": "ORCH-001",
        "customer_id": "CUST-12345",
        "intent": "service_upgrade",
        "steps": [
            {
                "step_id": "1",
                "agent_name": "billing-agent",
                "action": "get_current_plan",
                "target_system": "billing",
                "data_accessed": ["plan_details", "billing_address"],
            },
            {
                "step_id": "2",
                "agent_name": "crm-agent",
                "action": "update_plan",
                "target_system": "salesforce",
                "data_modified": ["plan_type", "monthly_charge"],
            },
        ],
    }


@pytest.fixture
def high_risk_execution_plan():
    """High-risk execution plan payload."""
    return {
        "mode": "execution_plan_verification",
        "plan_id": "PLAN-002",
        "orchestrator_id": "ORCH-001",
        "customer_id": "CUST-12345",
        "intent": "sim_swap",
        "steps": [
            {
                "step_id": "1",
                "agent_name": "identity-agent",
                "action": "sim_swap",
                "target_system": "provisioning",
                "data_accessed": ["payment_info", "ssn"],
                "data_modified": ["sim_number", "device_id"],
            },
            {
                "step_id": "2",
                "agent_name": "billing-agent",
                "action": "payment_method_update",
                "target_system": "billing",
                "data_modified": ["credit_card", "bank_account"],
            },
        ],
    }
