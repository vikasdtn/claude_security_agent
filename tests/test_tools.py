"""Tests for AgentCore Gateway tools."""

import pytest
from security_agent.tools.salesforce_tools import (
    get_customer_profile,
    verify_customer_identity,
    get_customer_interactions,
)
from security_agent.tools.billing_tools import (
    get_billing_status,
    verify_account_standing,
)
from security_agent.tools.servicenow_tools import (
    get_open_incidents,
    check_change_requests,
)
from security_agent.tools.validation_tools import (
    validate_customer_data,
    assess_data_exposure_risk,
)


class TestSalesforceTools:
    """Tests for Salesforce integration tools."""
    
    def test_get_customer_profile(self):
        """Test get_customer_profile tool."""
        result = get_customer_profile.fn(customer_id="CUST-001")
        
        assert result["tool"] == "salesforce_get_customer_profile"
        assert result["customer_id"] == "CUST-001"
        assert "gateway_endpoint" in result
    
    def test_verify_customer_identity(self):
        """Test verify_customer_identity tool."""
        result = verify_customer_identity.fn(
            customer_id="CUST-001",
            suburb="Sydney",
            address="123 Main St",
        )
        
        assert result["tool"] == "salesforce_verify_identity"
        assert result["verification_fields"]["suburb"] == "Sydney"
    
    def test_get_customer_interactions(self):
        """Test get_customer_interactions tool."""
        result = get_customer_interactions.fn(
            customer_id="CUST-001",
            limit=5,
        )
        
        assert result["tool"] == "salesforce_get_interactions"
        assert result["limit"] == 5


class TestBillingTools:
    """Tests for Billing system tools."""
    
    def test_get_billing_status(self):
        """Test get_billing_status tool."""
        result = get_billing_status.fn(customer_id="CUST-001")
        
        assert result["tool"] == "billing_get_status"
        assert result["customer_id"] == "CUST-001"
    
    def test_verify_account_standing(self):
        """Test verify_account_standing tool."""
        result = verify_account_standing.fn(customer_id="CUST-001")
        
        assert result["tool"] == "billing_verify_standing"


class TestServiceNowTools:
    """Tests for ServiceNow tools."""
    
    def test_get_open_incidents(self):
        """Test get_open_incidents tool."""
        result = get_open_incidents.fn(customer_id="CUST-001")
        
        assert result["tool"] == "servicenow_get_incidents"
    
    def test_check_change_requests(self):
        """Test check_change_requests tool."""
        result = check_change_requests.fn(customer_id="CUST-001")
        
        assert result["tool"] == "servicenow_check_changes"


class TestValidationTools:
    """Tests for validation tools."""
    
    def test_validate_customer_data(self):
        """Test validate_customer_data tool."""
        result = validate_customer_data.fn(
            customer_id="CUST-001",
            suburb="Sydney",
            address="123 Main St",
            otp_verified=True,
        )
        
        assert result["tool"] == "validate_customer_data"
        assert result["validation_points"]["otp_verified"] is True
    
    def test_assess_data_exposure_risk(self):
        """Test assess_data_exposure_risk tool."""
        result = assess_data_exposure_risk.fn(
            intent="plan_upgrade",
            data_fields=["plan_type", "billing_address"],
            target_systems=["salesforce", "billing"],
        )
        
        assert result["tool"] == "assess_data_exposure"
        assert result["intent"] == "plan_upgrade"
        assert len(result["data_fields"]) == 2
