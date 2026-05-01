"""Tests for Lambda/AgentCore handler."""

import pytest
import json
from unittest.mock import MagicMock, patch


class TestHandler:
    """Tests for handler functions."""
    
    @pytest.fixture
    def mock_agent(self):
        """Mock SecurityAgent."""
        with patch("security_agent.handler.SecurityAgent") as mock:
            mock_instance = MagicMock()
            mock_instance.process_request.return_value = {
                "status": "approved",
                "message": "Test response",
            }
            mock.return_value = mock_instance
            yield mock
    
    def test_handler_success(self, mock_agent, sample_intent_payload):
        """Test successful handler invocation."""
        from security_agent.handler import handler
        
        event = {"body": json.dumps(sample_intent_payload)}
        context = MagicMock()
        
        response = handler(event, context)
        
        assert response["statusCode"] == 200
        body = json.loads(response["body"])
        assert body["status"] == "approved"
    
    def test_handler_direct_payload(self, mock_agent, sample_intent_payload):
        """Test handler with direct payload (not in body)."""
        from security_agent.handler import handler
        
        context = MagicMock()
        
        response = handler(sample_intent_payload, context)
        
        assert response["statusCode"] == 200
    
    def test_handler_invalid_json(self, mock_agent):
        """Test handler with invalid JSON."""
        from security_agent.handler import handler
        
        event = {"body": "invalid json"}
        context = MagicMock()
        
        response = handler(event, context)
        
        assert response["statusCode"] == 400
        body = json.loads(response["body"])
        assert "error" in body
    
    def test_handler_error(self, mock_agent, sample_intent_payload):
        """Test handler error handling."""
        from security_agent.handler import handler
        
        # Make agent raise exception
        mock_agent.return_value.process_request.side_effect = Exception("Test error")
        
        event = {"body": json.dumps(sample_intent_payload)}
        context = MagicMock()
        
        response = handler(event, context)
        
        assert response["statusCode"] == 500
    
    def test_agentcore_handler(self, mock_agent, sample_intent_payload):
        """Test AgentCore handler entry point."""
        from security_agent.handler import agentcore_handler
        
        event = {"body": json.dumps(sample_intent_payload)}
        context = MagicMock()
        
        response = agentcore_handler(event, context)
        
        assert response["statusCode"] == 200
