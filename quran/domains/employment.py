"""Employment, work and professional ethics."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="employment",
    label="Employment and work",
    description="Jobs, duties, wages, workplace conduct and professional responsibility.",
    keywords=("employment", "employed", "employee", "employer", "job", "work", "working", "career", "salary", "wage", "wages", "payroll", "boss", "manager", "colleague", "coworker", "workplace", "office", "internship", "interview", "resign", "resignation", "overtime", "leave", "holiday pay", "contract", "freelance", "consulting", "professional ethics", "conflict of interest", "trade secret", "non-compete", "unpaid wages", "worker"),
    topics=(
        TopicSeed("job", "Employment", ("job", "employment", "career", "position", "role")),
        TopicSeed("wages", "Wages and payment", ("salary", "wage", "wages", "payroll", "overtime", "unpaid", "bonus")),
        TopicSeed("workplace", "Workplace conduct", ("workplace", "colleague", "coworker", "boss", "manager", "office")),
        TopicSeed("bank_job", "Working for a bank", ("work for a bank", "job at a bank", "bank job", "banking job", "work in a bank")),
        TopicSeed("duties", "Job duties and responsibility", ("job duties", "responsibilities", "job description", "role involves")),
        TopicSeed("ethics", "Professional ethics", ("conflict of interest", "confidentiality", "trade secret", "non-compete", "misconduct")),
        TopicSeed("employer", "Employer obligations", ("employer", "employee rights", "safe workplace", "exploitation", "withhold wages")),
    ),
    ambiguity=("bank_role",),
    rules="employment.yaml",
)
