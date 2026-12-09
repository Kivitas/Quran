"""Cybersecurity, ethical hacking and unauthorised access."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="cybersecurity",
    label="Cybersecurity",
    description="Authorised security research versus unauthorised access, harm and surveillance.",
    keywords=("cybersecurity", "cyber security", "hacking", "hacker", "penetration testing", "pentest", "vulnerability", "exploit", "malware", "ransomware", "phishing", "social engineering", "forensics", "security audit", "bug bounty", "responsible disclosure", "encryption", "password", "firewall", "unauthorised access", "unauthorized access", "data breach", "spyware", "keylogger", "ddos", "botnet", "zero-day", "security researcher"),
    topics=(
        TopicSeed("penetration_testing", "Penetration testing", ("penetration test", "pentest", "pentesting", "ethical hacking", "red team", "bug bounty", "authorised", "authorized", "scope")),
        TopicSeed("vulnerability_research", "Vulnerability research", ("vulnerability research", "zero-day", "cve", "responsible disclosure", "security research")),
        TopicSeed("malware_analysis", "Malware analysis", ("malware analysis", "reverse engineering malware", "sandbox analysis", "threat intelligence")),
        TopicSeed("unauthorised_access", "Unauthorised access", ("unauthorised access", "unauthorized access", "break into", "hack into", "stolen credentials", "without permission")),
        TopicSeed("data_theft", "Data theft and breach", ("steal data", "data theft", "exfiltrate", "database dump", "leaked data", "credential dump")),
        TopicSeed("surveillance", "Surveillance and privacy", ("surveillance", "spy on", "monitor someone", "stalkerware", "keylogger", "track my partner", "track my employee")),
        TopicSeed("security_tools", "Security tooling", ("scanner", "vulnerability scanner", "antivirus", "ids", "ips", "siem", "encryption tool", "password manager")),
        TopicSeed("training", "Training and education", ("ctf", "capture the flag", "lab environment", "training range", "course lab")),
        TopicSeed("fraud", "Digital fraud", ("fraud", "scam", "phishing kit", "carding", "credential phishing", "fake website")),
    ),
    ambiguity=("security_authorisation",),
    rules="cybersecurity.yaml",
)
