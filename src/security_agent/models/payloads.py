"""Payload models for Security Agent."""

from dataclasses import dataclass, field
from typing import Optional, List
from enum import Enum


class RiskLevel(Enum):
    """Risk level enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class VerificationStatus(Enum):
    """Verification status enumeration."""
    APPROVED = "approved"
    REJECTED = "rejected"
    PENDING_INFO = "pending_info"
    REQUIRES_REVIEW = "requires_review"


@dataclass
class IntentVerificationPayload:
    """Payload for intent verification mode."""
    customer_id: Optional[str] = None
    sms_otp_verified: Optional[bool] = None
    suburb: Optional[str] = None
    address: Optional[str] = None
    customer_intent: Optional[str] = None
    session_id: Optional[str] = None
    timestamp: Optional[str] = None
    
    def get_missing_fields(self) -> List[str]:
        """Return list of missing required fields."""
        required = ["customer_id", "sms_otp_verified", "customer_intent"]
        missing = []
        for field_name in required:
            if getattr(self, field_name) is None:
                missing.append(field_name)
        return missing
    
    def is_complete(self) -> bool:
        """Check if payload has all required fields."""
        return len(self.get_missing_fields()) == 0


@dataclass
class ExecutionStep:
    """Single step in execution plan."""
    step_id: str
    agent_name: str
    action: str
    target_system: Optional[str] = None
    data_accessed: Optional[List[str]] = None
    data_modified: Optional[List[str]] = None
    parameters: Optional[dict] = None


@dataclass
class ExecutionPlanPayload:
    """Payload for execution plan verification mode."""
    plan_id: str
    orchestrator_id: str
    customer_id: str
    intent: str
    steps: List[ExecutionStep] = field(default_factory=list)
    context: Optional[dict] = None


@dataclass
class RiskAssessmentResponse:
    """Risk assessment response."""
    risk_level: RiskLevel
    risk_score: float
    risk_factors: List[str]
    recommendations: List[str]
    details: Optional[dict] = None


@dataclass
class VerificationResponse:
    """Verification response from agent."""
    status: VerificationStatus
    risk_assessment: Optional[RiskAssessmentResponse] = None
    missing_fields: Optional[List[str]] = None
    message: str = ""
    session_id: Optional[str] = None
    metadata: Optional[dict] = None
