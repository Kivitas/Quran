"""Finance, banking, investment and gambling."""

from __future__ import annotations

from .base import Domain, TopicSeed

DOMAIN = Domain(
    id="finance",
    label="Finance and economics",
    description="Riba, banking, investment, insurance, gambling and commercial contracts.",
    keywords=("finance", "financial", "money", "bank", "banking", "loan", "interest", "riba", "mortgage", "invest", "investment", "stock", "stocks", "shares", "crypto", "cryptocurrency", "insurance", "takaful", "credit", "debt", "salary", "income", "profit", "trade", "trading", "tax", "zakat", "charity", "business", "company", "contract", "payment", "lending", "borrow", "borrowing", "savings"),
    topics=(
        TopicSeed("riba", "Riba and interest", ("riba", "interest", "usury", "apr", "compound interest")),
        TopicSeed("banking", "Banking", ("bank", "banking", "savings account", "current account", "overdraft", "bank account")),
        TopicSeed("mortgage", "Mortgage and home finance", ("mortgage", "home loan", "house loan", "property finance")),
        TopicSeed("credit", "Credit cards and buy-now-pay-later", ("credit card", "bnpl", "buy now pay later", "installment", "instalment", "late fee")),
        TopicSeed("islamic_finance", "Islamic finance", ("islamic finance", "sukuk", "murabaha", "mudarabah", "musharakah", "ijarah", "takaful")),
        TopicSeed("investment", "Stocks, funds and bonds", ("stock", "stocks", "shares", "etf", "fund", "bond", "dividend", "portfolio", "index fund")),
        TopicSeed("crypto", "Cryptocurrency and DeFi", ("crypto", "cryptocurrency", "bitcoin", "ethereum", "defi", "staking", "token", "nft", "web3")),
        TopicSeed("derivatives", "Derivatives and speculation", ("derivative", "futures", "options", "forex", "short selling", "day trading", "speculation", "leverage", "margin trading")),
        TopicSeed("gambling", "Gambling and betting", ("gambling", "gamble", "bet", "betting", "casino", "lottery", "wager", "poker", "roulette", "sports betting", "jackpot")),
        TopicSeed("insurance", "Insurance", ("insurance", "insure", "premium", "policy", "life insurance", "car insurance")),
        TopicSeed("employment_income", "Employment income", ("salary", "wage", "wages", "payroll", "bonus", "commission", "employment income")),
        TopicSeed("tax", "Taxes and public finance", ("tax", "taxes", "vat", "income tax", "customs duty")),
        TopicSeed("debt", "Debt and bankruptcy", ("debt", "loan", "borrow", "bankruptcy", "default", "debt collection")),
    ),
    ambiguity=("bank_role", "gambling_involvement", "income_mix"),
    rules="finance.yaml",
)
