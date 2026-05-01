"""Execution Plan Verification Mode Handler."""

import logging
from typing import List, Dict, Set
from dataclasses import asdict

from ..models.payloads import (
    ExecutionPlanPayload,
    ExecutionStep,
    VerificationResponse,
    RiskAssessmentResponse,
    RiskLevel,
    VerificationStatus,
)

logger = logging.getLogger(__name__)


class ExecutionPlanVerificationMode:
    """
    Handler for Execution Plan Verification Mode.
    
    Validates orchestrator execution plans for security risks,
    customer experience impact, and data consistency.
    """
    
    # Telco customer care best practices - sensitive data fields
    SENSITIVE_DATA_FIELDS = {
        "payment_info",
        "credit_card",
        "bank_account",
        "ssn",
        "tax_id",
        "password",
        "pin",
        "security_questions",
        "billing_address",
        "identity_documents",
    }
    
    # High-risk actions in telco context
    HIGH_RISK_ACTIONS = {
        "sim_swap",
        "port_out",
        "account_closure",
        "payment_method_update",
        "address_change",
        "plan_change",
        "service_disconnect",
        "credit_adjustment",
        "refund_process",
        "authorized_user_add",
    }
    
    # Systems requiring data consistency checks
    CONSISTENCY_CHECK_SYSTEMS = {
        "salesforce",
        "billing",
        "servicenow",
        "provisioning",
        "crm",
    }
    
    # Customer experience impact factors
    CX_IMPACT_FACTORS = {
        "service_interruption": 0.3,
        "billing_impact": 0.25,
        "multiple_system_updates": 0.2,
        "long_processing_time": 0.15,
        "manual_intervention_required": 0.2,
    }
    
    def __init__(self, agent_context: dict):
        """
        Initialize Execution Plan Verification Mode.
        
        Args:
            agent_context: Agent context with tools and memory access
        """
        self.context = agent_context
        self.tools = agent_context.get("tools", {})
        self.memory = agent_context.get("memory")
    
    def process(self, payload: ExecutionPlanPayload) -> VerificationResponse:
        """
        Process execution plan verification request.
        
        Args:
            payload: Execution plan payload from orchestrator
            
        Returns:
            Verification response with risk assessment
        """
        logger.info(f"Processing execution plan verification: {payload.plan_id}")
        
        # Store interaction in memory
        self._store_interaction(payload)
        
        # Perform comprehensive risk assessment
        risk_assessment = self._assess_plan_risk(payload)
        
        # Determine verification status
        status = self._determine_status(risk_assessment)
        
        return VerificationResponse(
            status=status,
            risk_assessment=risk_assessment,
            message=self._generate_message(status, risk_assessment),
            session_id=payload.plan_id,
            metadata={
                "mode": "execution_plan_verification",
                "orchestrator_id": payload.orchestrator_id,
                "step_count": len(payload.steps),
            }
        )
    
    def _store_interaction(self, payload: ExecutionPlanPayload) -> None:
        """Store interaction in AgentCore memory."""
        if self.memory:
            self.memory.store({
                "type": "execution_plan_verification",
                "plan_id": payload.plan_id,
                "orchestrator_id": payload.orchestrator_id,
                "customer_id": payload.customer_id,
                "intent": payload.intent,
                "step_count": len(payload.steps),
            })
    
    def _assess_plan_risk(self, payload: ExecutionPlanPayload) -> RiskAssessmentResponse:
        """
        Comprehensive risk assessment of execution plan.
        
        Args:
            payload: Execution plan payload
            
        Returns:
            Risk assessment with detailed analysis
        """
        risk_factors = []
        recommendations = []
        risk_score = 0.0
        
        # Analyze each step
        step_risks = self._analyze_steps(payload.steps)
        risk_factors.extend(step_risks["factors"])
        recommendations.extend(step_risks["recommendations"])
        risk_score += step_risks["score"]
        
        # Check data exposure risks
        exposure_risks = self._check_data_exposure(payload.steps)
        risk_factors.extend(exposure_risks["factors"])
        recommendations.extend(exposure_risks["recommendations"])
        risk_score += exposure_risks["score"]
        
        # Check data consistency risks
        consistency_risks = self._check_data_consistency(payload.steps)
        risk_factors.extend(consistency_risks["factors"])
        recommendations.extend(consistency_risks["recommendations"])
        risk_score += consistency_risks["score"]
        
        # Assess customer experience impact
        cx_risks = self._assess_cx_impact(payload.steps)
        risk_factors.extend(cx_risks["factors"])
        recommendations.extend(cx_risks["recommendations"])
        risk_score += cx_risks["score"]
        
        # Calculate final risk level
        risk_level = self._calculate_risk_level(risk_score)
        
        return RiskAssessmentResponse(
            risk_level=risk_level,
            risk_score=min(risk_score, 1.0),
            risk_factors=risk_factors,
            recommendations=recommendations,
            details={
                "plan_id": payload.plan_id,
                "customer_id": payload.customer_id,
                "intent": payload.intent,
                "analyzed_steps": len(payload.steps),
                "high_risk_steps": step_risks.get("high_risk_count", 0),
            }
        )
    
    def _analyze_steps(self, steps: List[ExecutionStep]) -> Dict:
        """Analyze individual execution steps for risks."""
        factors = []
        recommendations = []
        score = 0.0
        high_risk_count = 0
        
        for step in steps:
            # Check for high-risk actions
            if step.action.lower() in self.HIGH_RISK_ACTIONS:
                factors.append(f"High-risk action in step {step.step_id}: {step.action}")
                score += 0.15
                high_risk_count += 1
                recommendations.append(f"Require additional approval for {step.action}")
            
            # Check for sensitive data access
            if step.data_accessed:
                sensitive = set(step.data_accessed) & self.SENSITIVE_DATA_FIELDS
                if sensitive:
                    factors.append(f"Sensitive data access in step {step.step_id}: {sensitive}")
                    score += 0.1 * len(sensitive)
                    recommendations.append(f"Audit logging required for {sensitive}")
            
            # Check for data modification
            if step.data_modified:
                sensitive_mods = set(step.data_modified) & self.SENSITIVE_DATA_FIELDS
                if sensitive_mods:
                    factors.append(f"Sensitive data modification in step {step.step_id}")
                    score += 0.15 * len(sensitive_mods)
                    recommendations.append("Require dual approval for sensitive data changes")
        
        return {
            "factors": factors,
            "recommendations": recommendations,
            "score": min(score, 0.4),
            "high_risk_count": high_risk_count,
        }
    
    def _check_data_exposure(self, steps: List[ExecutionStep]) -> Dict:
        """Check for potential data exposure risks."""
        factors = []
        recommendations = []
        score = 0.0
        
        # Track data flow across steps
        accessed_data: Set[str] = set()
        target_systems: Set[str] = set()
        
        for step in steps:
            if step.data_accessed:
                accessed_data.update(step.data_accessed)
            if step.target_system:
                target_systems.add(step.target_system)
        
        # Check for cross-system data exposure
        if len(target_systems) > 2 and accessed_data & self.SENSITIVE_DATA_FIELDS:
            factors.append("Sensitive data accessed across multiple systems")
            score += 0.2
            recommendations.append("Implement data masking for cross-system transfers")
        
        # Check for excessive data access
        if len(accessed_data) > 5:
            factors.append(f"Excessive data access: {len(accessed_data)} fields")
            score += 0.1
            recommendations.append("Apply principle of least privilege")
        
        return {
            "factors": factors,
            "recommendations": recommendations,
            "score": min(score, 0.3),
        }
    
    def _check_data_consistency(self, steps: List[ExecutionStep]) -> Dict:
        """Check for data consistency risks across systems."""
        factors = []
        recommendations = []
        score = 0.0
        
        # Track systems being modified
        modified_systems: Set[str] = set()
        
        for step in steps:
            if step.target_system and step.data_modified:
                modified_systems.add(step.target_system.lower())
        
        # Check for multi-system modifications
        consistency_systems = modified_systems & self.CONSISTENCY_CHECK_SYSTEMS
        if len(consistency_systems) > 1:
            factors.append(f"Data modifications across multiple systems: {consistency_systems}")
            score += 0.15
            recommendations.append("Implement transaction rollback capability")
            recommendations.append("Add data consistency validation step")
        
        # Check for billing and CRM sync
        if "billing" in modified_systems and "salesforce" in modified_systems:
            factors.append("Billing and CRM modifications require sync validation")
            score += 0.1
            recommendations.append("Add billing-CRM reconciliation check")
        
        return {
            "factors": factors,
            "recommendations": recommendations,
            "score": min(score, 0.25),
        }
    
    def _assess_cx_impact(self, steps: List[ExecutionStep]) -> Dict:
        """Assess customer experience impact."""
        factors = []
        recommendations = []
        score = 0.0
        
        # Check for service interruption actions
        service_actions = {"service_disconnect", "service_suspend", "sim_swap"}
        for step in steps:
            if step.action.lower() in service_actions:
                factors.append(f"Potential service interruption: {step.action}")
                score += self.CX_IMPACT_FACTORS["service_interruption"]
                recommendations.append("Notify customer before service changes")
        
        # Check for multiple system updates
        target_systems = {s.target_system for s in steps if s.target_system}
        if len(target_systems) > 3:
            factors.append("Multiple system updates may cause delays")
            score += self.CX_IMPACT_FACTORS["multiple_system_updates"]
            recommendations.append("Consider batching updates to reduce latency")
        
        # Check for billing impact
        billing_steps = [s for s in steps if s.target_system and "billing" in s.target_system.lower()]
        if billing_steps:
            factors.append("Plan includes billing system changes")
            score += self.CX_IMPACT_FACTORS["billing_impact"]
            recommendations.append("Ensure billing changes are communicated to customer")
        
        return {
            "factors": factors,
            "recommendations": recommendations,
            "score": min(score, 0.3),
        }
    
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
            return VerificationStatus.APPROVED  # With recommendations
        return VerificationStatus.APPROVED
    
    def _generate_message(
        self,
        status: VerificationStatus,
        risk: RiskAssessmentResponse
    ) -> str:
        """Generate human-readable status message."""
        if status == VerificationStatus.APPROVED:
            if risk.risk_level == RiskLevel.MEDIUM:
                return f"Plan approved with recommendations. Risk factors identified: {len(risk.risk_factors)}"
            return "Execution plan verified successfully."
        elif status == VerificationStatus.REJECTED:
            return f"Plan rejected due to critical risks: {', '.join(risk.risk_factors[:2])}"
        elif status == VerificationStatus.REQUIRES_REVIEW:
            return f"Manual review required. High-risk factors: {', '.join(risk.risk_factors[:2])}"
        return "Verification status pending."
