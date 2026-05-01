"""Intent Verification Mode Handler."""

import logging
from typing import Optional
from dataclasses import asdict

from ..models.payloads import (
    IntentVerificationPayload,
    VerificationResponse,
    RiskAssessmentResponse,
    RiskLevel,
    VerificationStatus,
)

logger = logging.getLogger(__name__)


class IntentVerificationMode:
    """
    Handler for Intent Verification Mode.
    
    Validates customer intent payloads from Amazon Connect,
    assesses security risks, and verifies customer identity.
    """
    
    # Risk weights for different factors
    RISK_WEIGHTS = {
        "otp_not_verified": 0.4,
        "missing_address": 0.15,
        "missing_suburb": 0.1,
        "high_risk_intent": 0.25,
        "identity_mismatch": 0.35,
        "account_issues": 0.2,
    }
    
    # High-risk intents requiring additional verification
    HIGH_RISK_INTENTS = [
        "account_closure",
        "payment_method_change",
        "address_change",
        "plan_upgrade",
        "service_cancellation",
        "password_reset",
        "sim_swap",
        "port_out",
        "add_authorized_user",
    ]
    
    def __init__(self, agent_context: dict):
        """
        Initialize Intent Verification Mode.
        
        Args:
            agent_context: Agent context with tools and memory access
        """
        self.context = agent_context
        self.tools = agent_context.get("tools", {})
        self.memory = agent_context.get("memory")
    
    def process(self, payload: IntentVerificationPayload) -> VerificationResponse:
        """
        Process intent verification request.
        
        Args:
            payload: Intent verification payload from Connect
            
        Returns:
            Verification response with risk assessment
        """
        logger.info(f"Processing intent verification for session: {payload.session_id}")
        
        # Store interaction in memory
        self._store_interaction(payload)
        
        # Check for missing required fields
        missing_fields = payload.get_missing_fields()
        if missing_fields:
            return self._create_pending_response(missing_fields, payload)
        
        # Perform risk assessment
        risk_assessment = self._assess_risk(payload)
        
        # Determine verification status based on risk
        status = self._determine_status(risk_assessment)
        
        return VerificationResponse(
            status=status,
            risk_assessment=risk_assessment,
            message=self._generate_message(status, risk_assessment),
            session_id=payload.session_id,
            metadata={"mode": "intent_verification"}
        )
    
    def _store_interaction(self, payload: IntentVerificationPayload) -> None:
        """Store interaction in AgentCore memory."""
        if self.memory:
            self.memory.store({
                "type": "intent_verification",
                "session_id": payload.session_id,
                "customer_id": payload.customer_id,
                "intent": payload.customer_intent,
                "timestamp": payload.timestamp,
            })
    
    def _create_pending_response(
        self,
        missing_fields: list,
        payload: IntentVerificationPayload
    ) -> VerificationResponse:
        """Create response requesting missing information."""
        return VerificationResponse(
            status=VerificationStatus.PENDING_INFO,
            missing_fields=missing_fields,
            message=f"Additional information required: {', '.join(missing_fields)}",
            session_id=payload.session_id,
            metadata={
                "mode": "intent_verification",
                "reason": "incomplete_payload"
            }
        )
    
    def _assess_risk(self, payload: IntentVerificationPayload) -> RiskAssessmentResponse:
        """
        Assess security risk of the intent.
        
        Args:
            payload: Complete intent verification payload
            
        Returns:
            Risk assessment with score and factors
        """
        risk_factors = []
        risk_score = 0.0
        recommendations = []
        
        # Check OTP verification
        if not payload.sms_otp_verified:
            risk_factors.append("SMS OTP not verified")
            risk_score += self.RISK_WEIGHTS["otp_not_verified"]
            recommendations.append("Request SMS OTP verification")
        
        # Check for high-risk intent
        if payload.customer_intent and payload.customer_intent.lower() in self.HIGH_RISK_INTENTS:
            risk_factors.append(f"High-risk intent: {payload.customer_intent}")
            risk_score += self.RISK_WEIGHTS["high_risk_intent"]
            recommendations.append("Perform additional identity verification")
        
        # Check address information
        if not payload.address:
            risk_factors.append("Address not provided")
            risk_score += self.RISK_WEIGHTS["missing_address"]
            recommendations.append("Request address verification")
        
        if not payload.suburb:
            risk_factors.append("Suburb not provided")
            risk_score += self.RISK_WEIGHTS["missing_suburb"]
        
        # Determine risk level
        risk_level = self._calculate_risk_level(risk_score)
        
        return RiskAssessmentResponse(
            risk_level=risk_level,
            risk_score=min(risk_score, 1.0),
            risk_factors=risk_factors,
            recommendations=recommendations,
            details={
                "customer_id": payload.customer_id,
                "intent": payload.customer_intent,
                "otp_verified": payload.sms_otp_verified,
            }
        )
    
    def _calculate_risk_level(self, score: float) -> RiskLevel:
        """Calculate risk level from score."""
        if score >= 0.7:
            return RiskLevel.CRITICAL
        elif score >= 0.5:
            return RiskLevel.HIGH
        elif score >= 0.3:
            return RiskLevel.MEDIUM
        return RiskLevel.LOW
    
    def _determine_status(self, risk: RiskAssessmentResponse) -> VerificationStatus:
        """Determine verification status based on risk assessment."""
        if risk.risk_level == RiskLevel.CRITICAL:
            return VerificationStatus.REJECTED
        elif risk.risk_level == RiskLevel.HIGH:
            return VerificationStatus.REQUIRES_REVIEW
        elif risk.risk_level == RiskLevel.MEDIUM:
            return VerificationStatus.REQUIRES_REVIEW
        return VerificationStatus.APPROVED
    
    def _generate_message(
        self,
        status: VerificationStatus,
        risk: RiskAssessmentResponse
    ) -> str:
        """Generate human-readable status message."""
        messages = {
            VerificationStatus.APPROVED: "Intent verified successfully with acceptable risk level.",
            VerificationStatus.REJECTED: f"Intent rejected due to critical risk factors: {', '.join(risk.risk_factors[:2])}",
            VerificationStatus.REQUIRES_REVIEW: f"Manual review required. Risk factors: {', '.join(risk.risk_factors[:2])}",
            VerificationStatus.PENDING_INFO: "Additional information required for verification.",
        }
        return messages.get(status, "Verification status unknown.")
