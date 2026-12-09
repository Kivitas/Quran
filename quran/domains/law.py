"""Law, courts and legal professions."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="law",
    label="Law and justice",
    description="Courts, legal practice, contracts and justice.",
    keywords=("law", "legal", "lawyer", "attorney", "solicitor", "barrister", "court", "judge", "litigation", "lawsuit", "contract law", "criminal law", "family law", "prosecution", "defence", "defense", "witness", "testimony", "evidence", "arbitration", "mediation", "notary", "power of attorney", "legal advice", "settlement", "fine", "prison", "sentencing"),
    topics=(
        TopicSeed("courts", "Courts and litigation", ("court", "judge", "litigation", "lawsuit", "trial")),
        TopicSeed("lawyer", "Legal profession", ("lawyer", "attorney", "solicitor", "barrister", "legal practice")),
        TopicSeed("contracts", "Contracts", ("contract", "agreement", "clause", "breach of contract")),
        TopicSeed("evidence", "Evidence and testimony", ("witness", "testimony", "evidence", "perjury")),
        TopicSeed("justice", "Justice and sentencing", ("justice", "sentencing", "prison", "punishment", "fine")),
        TopicSeed("arbitration", "Arbitration and mediation", ("arbitration", "mediation", "settlement", "dispute resolution")),
    ),
    rules="law.yaml",
)
