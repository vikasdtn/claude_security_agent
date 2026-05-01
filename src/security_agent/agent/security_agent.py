"""Core Security Agent implementation using Strands SDK."""

import logging
import json
from typing import Optional, Dict, Any
from dataclasses import asdict

from strands import Agent
from strands.models.bedrock import BedrockModel

from ..models.payloads import (
    IntentVerificationPayload,
    ExecutionPlanPayload,
    ExecutionStep,
    VerificationResponse,
    VerificationStatus,
)
from ..modes.intent_verification import IntentVerificationMode
from ..modes.execution_plan_verification import ExecutionPlanVerificationMode
from ..tools import (
    get_customer_profile,
    verify_customer_identity,
    get_customer_interactions,
    get_security_policies,
    get_compliance_requirements,
    get_billing_status,
    verify_account_standing,
    get_open_incidents,
    check_change_requests,
    validate_customer_data,
    assess_data_exposure_risk,
)

logger = logging.getLogger(__name__)


class SecurityAgent:
    """
    Security Agent for intent and execution plan verification.
    
    Uses Strands SDK with Claude model for reasoning and
    AgentCore Gateway for external system integration.
    """
    
    SYSTEM_PROMPT = """You are a Security Verification Agent for a telecommunications company.
Your role is to assess security risks and verify customer intents and execution plans.

You operate in two modes:
1. Intent Verification Mode: Validate customer intent payloads, assess identity verification,
   and determine risk levels for customer requests.
2. Execution Plan Verification Mode: Analyze orchestrator execution plans for security risks,
   data exposure, customer experience impact, and data consistency issues.

When assessing risks, consider:
- Customer identity verification status (OTP, address matching)
- Sensitivity of requested actions (account changes, payment updates)
- Data exposure across systems
- Compliance with telco regulations
- Customer experience impact
- Data consistency across CRM, billing, and service systems

Always provide clear risk assessments with actionable recommendations.
Use the available tools to verify customer data and assess risks through the AgentCore Gateway.
"""
    
    def __init__(
        self,
        model_id: str = "anthropic.claude-3-5-sonnet-20241022-v2:0",
        region: str = "us-east-1",
        memory_config: Optional[Dict] = None,
    ):
        """
        Initialize Security Agent.
        
        Args:
            model_id: Bedrock model ID for Claude
            region: AWS region for Bedrock
            memory_config: AgentCore memory configuration
        """
        self.model_id = model_id
        self.region = region
        self.memory_config = memory_config or {}
        
        # Initialize Strands agent with Claude model
        self.model = BedrockModel(
            model_id=model_id,
            region_name=region,
        )
        
        # Register tools
        self.tools = [
            get_customer_profile,
            verify_customer_identity,
            get_customer_interactions,
            get_security_policies,
            get_compliance_requirements,
            get_billing_status,
            verify_account_standing,
            get_open_incidents,
            check_change_requests,
            validate_customer_data,
            assess_data_exposure_risk,
        ]
        
        # Create Strands agent
        self.agent = Agent(
            model=self.model,
            tools=self.tools,
            system_prompt=self.SYSTEM_PROMPT,
        )
        
        # Initialize memory (AgentCore memory module)
        self.memory = self._init_memory()
        
        # Initialize mode handlers
        self.agent_context = {
            "tools": self.tools,
            "memory": self.memory,
            "agent": self.agent,
        }
        self.intent_mode = IntentVerificationMode(self.agent_context)
        self.execution_plan_mode = ExecutionPlanVerificationMode(self.agent_context)
        
        logger.info(f"Security Agent initialized with model: {model_id}")
    
    def _init_memory(self):
        """Initialize AgentCore memory module."""
        # AgentCore memory integration
        # In production, this connects to AgentCore memory service
        return AgentCoreMemory(self.memory_config)
    
    def process_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process incoming verification request.
        
        Args:
            payload: Request payload with mode and data
            
        Returns:
            Verification response as dictionary
        """
        mode = payload.get("mode", "").lower()
        
        if mode == "intent_verification":
            return self._process_intent_verification(payload)
        elif mode == "execution_plan_verification":
            return self._process_execution_plan_verification(payload)
        else:
            return self._create_error_response(f"Unknown mode: {mode}")
    
    def _process_intent_verification(self, payload: Dict) -> Dict:
        """Process intent verification request."""
        try:
            # Parse payload
            intent_payload = IntentVerificationPayload(
                customer_id=payload.get("customer_id"),
                sms_otp_verified=payload.get("sms_otp_verified"),
                suburb=payload.get("suburb"),
                address=payload.get("address"),
                customer_intent=payload.get("customer_intent"),
                session_id=payload.get("session_id"),
                timestamp=payload.get("timestamp"),
            )
            
            # Use LLM reasoning for incomplete payloads
            if not intent_payload.is_complete():
                reasoning_result = self._llm_reason_incomplete_payload(intent_payload)
                if reasoning_result.get("request_more_info"):
                    response = self.intent_mode._create_pending_response(
                        intent_payload.get_missing_fields(),
                        intent_payload
                    )
                    return self._response_to_dict(response)
            
            # Process through intent verification mode
            response = self.intent_mode.process(intent_payload)
            
            # Enhance with LLM reasoning
            enhanced_response = self._enhance_with_llm_reasoning(response, intent_payload)
            
            return self._response_to_dict(enhanced_response)
            
        except Exception as e:
            logger.error(f"Intent verification error: {e}")
            return self._create_error_response(str(e))
    
    def _process_execution_plan_verification(self, payload: Dict) -> Dict:
        """Process execution plan verification request."""
        try:
            # Parse steps
            steps = []
            for step_data in payload.get("steps", []):
                step = ExecutionStep(
                    step_id=step_data.get("step_id", ""),
                    agent_name=step_data.get("agent_name", ""),
                    action=step_data.get("action", ""),
                    target_system=step_data.get("target_system"),
                    data_accessed=step_data.get("data_accessed"),
                    data_modified=step_data.get("data_modified"),
                    parameters=step_data.get("parameters"),
                )
                steps.append(step)
            
            # Create execution plan payload
            plan_payload = ExecutionPlanPayload(
                plan_id=payload.get("plan_id", ""),
                orchestrator_id=payload.get("orchestrator_id", ""),
                customer_id=payload.get("customer_id", ""),
                intent=payload.get("intent", ""),
                steps=steps,
                context=payload.get("context"),
            )
            
            # Process through execution plan verification mode
            response = self.execution_plan_mode.process(plan_payload)
            
            return self._response_to_dict(response)
            
        except Exception as e:
            logger.error(f"Execution plan verification error: {e}")
            return self._create_error_response(str(e))
    
    def _llm_reason_incomplete_payload(self, payload: IntentVerificationPayload) -> Dict:
        """Use LLM to reason about incomplete payload risks."""
        missing = payload.get_missing_fields()
        
        prompt = f"""Analyze this incomplete customer verification request:
        
Customer ID: {payload.customer_id}
OTP Verified: {payload.sms_otp_verified}
Intent: {payload.customer_intent}
Missing Fields: {missing}

Assess the security risk of proceeding without the missing information.
Should we request more details or can we proceed with risk assessment?
"""
        
        result = self.agent(prompt)
        
        # Parse LLM response for decision
        response_text = str(result).lower()
        request_more = "request" in response_text or "missing" in response_text
        
        return {
            "request_more_info": request_more,
            "reasoning": str(result),
        }
    
    def _enhance_with_llm_reasoning(
        self,
        response: VerificationResponse,
        payload: IntentVerificationPayload
    ) -> VerificationResponse:
        """Enhance response with LLM reasoning."""
        if response.status in [VerificationStatus.REQUIRES_REVIEW, VerificationStatus.REJECTED]:
            prompt = f"""Review this security assessment:

Customer Intent: {payload.customer_intent}
Risk Level: {response.risk_assessment.risk_level.value if response.risk_assessment else 'N/A'}
Risk Factors: {response.risk_assessment.risk_factors if response.risk_assessment else []}

Provide additional security recommendations for this case.
"""
            
            result = self.agent(prompt)
            
            if response.metadata is None:
                response.metadata = {}
            response.metadata["llm_reasoning"] = str(result)
        
        return response
    
    def _response_to_dict(self, response: VerificationResponse) -> Dict:
        """Convert response to dictionary."""
        result = {
            "status": response.status.value,
            "message": response.message,
            "session_id": response.session_id,
        }
        
        if response.risk_assessment:
            result["risk_assessment"] = {
                "risk_level": response.risk_assessment.risk_level.value,
                "risk_score": response.risk_assessment.risk_score,
                "risk_factors": response.risk_assessment.risk_factors,
                "recommendations": response.risk_assessment.recommendations,
            }
        
        if response.missing_fields:
            result["missing_fields"] = response.missing_fields
        
        if response.metadata:
            result["metadata"] = response.metadata
        
        return result
    
    def _create_error_response(self, error: str) -> Dict:
        """Create error response."""
        return {
            "status": "error",
            "message": f"Processing error: {error}",
            "error": error,
        }


class AgentCoreMemory:
    """AgentCore Memory Module integration."""
    
    def __init__(self, config: Dict):
        """Initialize memory with configuration."""
        self.config = config
        self.interactions = []
    
    def store(self, data: Dict) -> None:
        """Store interaction in memory."""
        self.interactions.append(data)
        logger.debug(f"Stored interaction: {data.get('type')}")
    
    def retrieve(self, query: Dict) -> list:
        """Retrieve interactions matching query."""
        results = []
        for interaction in self.interactions:
            if all(interaction.get(k) == v for k, v in query.items()):
                results.append(interaction)
        return results
    
    def get_session_history(self, session_id: str) -> list:
        """Get all interactions for a session."""
        return [i for i in self.interactions if i.get("session_id") == session_id]
