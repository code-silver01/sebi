"""
Fixed obligation category taxonomy.

These 6 categories map to the dashboard tiles. The LLM assigns a category
during obligation extraction. If confidence < 0.7, the obligation is flagged
for manual review.

Regulatory Corpus: SEBI Master Circular for Stock Brokers
(SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/90, 17 June 2025)
"""

CATEGORIES = {
    "registration_governance": {
        "label": "Registration & Governance",
        "icon": "📋",
        "keywords": [
            "registration", "governance", "net worth", "DDPI",
            "KYC", "nomination", "qualified stock broker", "QSB",
            "annual compliance", "internal audit", "fit and proper"
        ]
    },
    "risk_management": {
        "label": "Risk Management",
        "icon": "🛡️",
        "keywords": [
            "risk", "margin", "exposure", "surveillance",
            "early warning", "concentration risk", "stress test",
            "real-time monitoring", "position limit"
        ]
    },
    "cybersecurity": {
        "label": "Cybersecurity",
        "icon": "🔒",
        "keywords": [
            "cyber", "security", "CSCRF", "system audit",
            "data protection", "business continuity", "disaster recovery",
            "technology", "IT infrastructure", "vulnerability"
        ]
    },
    "grievance_redressal": {
        "label": "Grievance Redressal",
        "icon": "📞",
        "keywords": [
            "grievance", "complaint", "SCORES", "redressal",
            "investor protection", "dispute", "arbitration",
            "15 working days", "client complaint"
        ]
    },
    "algo_trading": {
        "label": "Algo Trading",
        "icon": "🤖",
        "keywords": [
            "algo", "algorithm", "algorithmic", "API", "Algo-ID",
            "OPS", "orders per second", "static IP", "OAuth",
            "black box", "empanelment", "DMA", "direct market access",
            "co-location", "IBT"
        ]
    },
    "margin_funds": {
        "label": "Margin & Funds",
        "icon": "💰",
        "keywords": [
            "margin", "client funds", "segregation", "collateral",
            "pledge", "settlement", "running account", "pay-in",
            "pay-out", "interest", "bank account"
        ]
    }
}

CATEGORY_KEYS = list(CATEGORIES.keys())
CATEGORY_LABELS = {k: v["label"] for k, v in CATEGORIES.items()}


def get_category_label(key: str) -> str:
    """Get display label for a category key."""
    return CATEGORIES.get(key, {}).get("label", key.replace("_", " ").title())


def get_category_icon(key: str) -> str:
    """Get emoji icon for a category key."""
    return CATEGORIES.get(key, {}).get("icon", "📄")
