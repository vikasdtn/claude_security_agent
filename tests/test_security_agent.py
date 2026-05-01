"""Tests for Security Agent core."""

import pytest
from unittest.mock import MagicMock, patch


class TestSecurityAgent:
    """Tests for SecurityAgent class."""
    
    @pytest.fixture
    def mock_dependencies(self):
        """Mock all external dependencies."""
        with patch("security_agent.agent.security_agent.BedrockModel") as mock_model, \
             patch("security_agent.agent.security_agent.Agent") as mock_agent:
            mock_model_instance = MagicMock()
            mock_model.return_value = mock_model_instance
            
            mock_agent_instance = MagicMock()
            mock_agent_instance.return_value = "Mock response"
            mock_agent.return_value = mock_agent_instance
            
            yield {
                "model": mock_model,
                "agent": mock_agent,
            }
    
    def test_agent_initialization(self, mock_dependencies):
        """Test agent initialization."""
        from security_agent.agent.security_agent import SecurityAgent
        
        agent = SecurityAgent(
            model_id="test-model",
            region="us-east-1",
        )
        
        assert agent is not None
        assert agent.model_id == "test-model"
        assert agent.region == "us-east-1"
    
    def test_process_intent_verification(self, mock_dependencies, sample_intent_payload):
        """Test processing intent verification request."""
        from security_agent.agent.security_agent import SecurityAgent
        
        agent = SecurityAgent()
        result = agent.process_request(sample_intent_payload)
        
        assert "status" in result
        assert result["status"] in ["approved", "rejected", "pending_info", "requires_review"]
    
    def test_process_incomplete_intent(self, mock_dependencies, sample_incomplete_payload):
        """Test processing incomplete intent payload."""
        from security_agent.agent.security_agent import SecurityAgent
        
        agent = SecurityAgent()
        result = agent.process_request(sample_incomplete_payload)
        
        assert result["status"] == "pending_info"
        assert "missing_fields" in result
    
    def test_process_execution_plan(self, mock_dependencies, sample_execution_plan_payload):
        """Test processing execution plan verification request."""
        from security_agent.agent.security_agent import SecurityAgent
        
        agent = SecurityAgent()
        result = agent.process_request(sample_execution_plan_payload)
        
        assert "status" in result
        assert "risk_assessment" in result
    
    def test_process_high_risk_plan(self, mock_dependencies, high_risk_execution_plan):
        """Test processing high-risk execution plan."""
        from security_agent.agent.security_agent import SecurityAgent
        
        agent = SecurityAgent()
        result = agent.process_request(high_risk_execution_plan)
        
        assert result["status"] in ["rejected", "requires_review"]
        assert result["risk_assessment"]["risk_level"] in ["high", "critical"]
    
    def test_unknown_mode_error(self, mock_dependencies):
        """Test error handling for unknown mode."""
        from security_agent.agent.security_agent import SecurityAgent
        
        agent = SecurityAgent()
        result = agent.process_request({"mode": "unknown_mode"})
        
        assert result["status"] == "error"
        assert "Unknown mode" in result["message"]
    
    def test_error_handling(self, mock_dependencies):
        """Test error handling for invalid payload."""
        from security_agent.agent.security_agent import SecurityAgent
        
        agent = SecurityAgent()
        
        # Test with malformed payload
        result = agent.process_request({
            "mode": "intent_verification",
            "invalid_field": "value",
        })
        
        # Should handle gracefully
        assert "status" in result


class TestAgentCoreMemory:
    """Tests for AgentCore Memory module."""
    
    def test_memory_store(self):
        """Test storing interaction in memory."""
        from security_agent.agent.security_agent import AgentCoreMemory
        
        memory = AgentCoreMemory({})
        memory.store({
            "type": "test",
            "session_id": "SESSION-001",
            "data": "test_data",
        })
        
        assert len(memory.interactions) == 1
    
    def test_memory_retrieve(self):
        """Test retrieving interactions from memory."""
        from security_agent.agent.security_agent import AgentCoreMemory
        
        memory = AgentCoreMemory({})
        memory.store({"type": "test", "session_id": "SESSION-001"})
        memory.store({"type": "test", "session_id": "SESSION-002"})
        memory.store({"type": "other", "session_id": "SESSION-001"})
        
        results = memory.retrieve({"type": "test"})
        
        assert len(results) == 2
    
    def test_memory_get_session_history(self):
        """Test getting session history."""
        from security_agent.agent.security_agent import AgentCoreMemory
        
        memory = AgentCoreMemory({})
        memory.store({"session_id": "SESSION-001", "step": 1})
        memory.store({"session_id": "SESSION-001", "step": 2})
        memory.store({"session_id": "SESSION-002", "step": 1})
        
        history = memory.get_session_history("SESSION-001")
        
        assert len(history) == 2
        assert all(h["session_id"] == "SESSION-001" for h in history)
