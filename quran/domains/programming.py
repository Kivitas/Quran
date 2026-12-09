"""Software development as a jurisprudential domain."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="programming",
    label="Programming and software development",
    description="Writing, licensing, selling and maintaining software, and the purpose of the code.",
    keywords=("programming", "program", "programmer", "code", "coding", "developer", "software", "app", "application", "website", "web development", "backend", "frontend", "api", "database", "python", "javascript", "typescript", "java", "c++", "c#", "rust", "golang", "open source", "open-source", "freelance", "freelancing", "saas", "deploy", "server", "cloud", "package manager", "dependency", "automation", "script", "bot", "scraping", "scraper", "browser extension", "game development", "game dev", "mobile app", "desktop app", "software license", "licensing", "copyright", "piracy", "reverse engineering"),
    topics=(
        TopicSeed("development", "Writing software", ("write code", "writing code", "programming", "developing", "building an app", "software development", "coding")),
        TopicSeed("interest_calculator", "Software that calculates interest", ("interest calculator", "calculates interest", "loan calculator", "mortgage calculator")),
        TopicSeed("gambling_software", "Gambling software", ("gambling app", "gambling application", "betting app", "casino software", "gambling platform", "sportsbook", "betting platform")),
        TopicSeed("fraud_software", "Fraud and deception software", ("fraud", "scam", "phishing", "fake login", "carding", "money laundering")),
        TopicSeed("security_software", "Security software", ("cybersecurity", "security scanner", "vulnerability scanner", "penetration testing", "pentest", "malware analysis", "antivirus", "firewall")),
        TopicSeed("ecommerce", "E-commerce and payment systems", ("online shop", "ecommerce", "e-commerce", "payment gateway", "checkout", "cart", "marketplace", "dropshipping")),
        TopicSeed("licensing", "Licensing, copyright and piracy", ("license", "licence", "licensing", "copyright", "pirated", "piracy", "cracked software", "reverse engineering", "open source license", "gpl")),
        TopicSeed("privacy", "Privacy, tracking and analytics", ("tracking", "analytics", "user data", "privacy", "cookies", "fingerprinting", "surveillance", "personal data", "gdpr")),
        TopicSeed("crypto_software", "Cryptocurrency software", ("crypto exchange", "wallet app", "smart contract", "defi protocol", "crypto trading bot")),
        TopicSeed("advertising", "Advertising and monetisation", ("advertising", "ads", "ad network", "monetisation", "monetization", "in-app purchases", "subscription")),
        TopicSeed("employment", "Developer employment and freelancing", ("freelance", "freelancing", "contract developer", "software consulting", "developer job", "engineering job")),
        TopicSeed("automation", "Automation and bots", ("automation", "automated", "bot", "scraper", "web scraping", "crawler")),
    ),
    ambiguity=("software_purpose", "gambling_involvement", "income_mix"),
    rules="programming.yaml",
)
