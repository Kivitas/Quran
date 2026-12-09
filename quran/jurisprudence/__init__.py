"""Islamic jurisprudence modelling: rules, schools, usul and bounded principles."""

from __future__ import annotations

from .consensus import ConsensusRecord, ConsensusRegistry
from .darurah import NecessityAssessment, NecessityRequest, assess_necessity
from .disagreement import DisagreementRecord, DisagreementRegistry
from .evidence import EvidenceBundle, EvidenceResolver
from .istihsan import IstihsanAssessment, IstihsanRequest, assess_istihsan
from .madhhabs import PROFILES, MadhhabProfile, MadhhabRegistry
from .maslahah import MAQASID, MaslahahAssessment, assess_maslahah
from .qiyas import QiyasEngine, QiyasRequest, QiyasResult
from .rulings import RULING_NOTES, Rule, RuleSet, parse_rule
from .urf import UrfAssessment, UrfRequest, assess_urf
from .usul import (
    PRINCIPLES,
    AssessmentStatus,
    Principle,
    PrincipleAssessment,
    PrincipleCategory,
    UsulRegistry,
)

__all__ = [
    "MAQASID",
    "PRINCIPLES",
    "PROFILES",
    "RULING_NOTES",
    "AssessmentStatus",
    "ConsensusRecord",
    "ConsensusRegistry",
    "DisagreementRecord",
    "DisagreementRegistry",
    "EvidenceBundle",
    "EvidenceResolver",
    "IstihsanAssessment",
    "IstihsanRequest",
    "MadhhabProfile",
    "MadhhabRegistry",
    "MaslahahAssessment",
    "NecessityAssessment",
    "NecessityRequest",
    "Principle",
    "PrincipleAssessment",
    "PrincipleCategory",
    "QiyasEngine",
    "QiyasRequest",
    "QiyasResult",
    "Rule",
    "RuleSet",
    "UrfAssessment",
    "UrfRequest",
    "UsulRegistry",
    "assess_istihsan",
    "assess_maslahah",
    "assess_necessity",
    "assess_urf",
    "parse_rule",
]
