"""Replaceable knowledge base templates so Quill works across domains."""

from __future__ import annotations

from app.data.seed_data import CATEGORIES_SEED, UNIVERSITY_FAQS

SAAS_SUPPORT_CATEGORIES = [
    {
        "name": "Account & Billing",
        "description": "Subscription tiers, invoicing, payment retries, seat upgrades, and cancellations.",
        "color": "#0F766E",
        "icon": "CreditCard",
        "display_order": 1,
    },
    {
        "name": "Security & SSO",
        "description": "SAML SSO, SCIM provisioning, 2FA, RBAC permissions, and audit logs.",
        "color": "#0369A1",
        "icon": "ShieldCheck",
        "display_order": 2,
    },
    {
        "name": "API & Webhooks",
        "description": "API keys, rate limits, webhook signature verification, and SDK troubleshooting.",
        "color": "#4338CA",
        "icon": "Code2",
        "display_order": 3,
    },
]

SAAS_SUPPORT_FAQS = [
    {
        "id": "saas-01",
        "category": "Account & Billing",
        "question": "How do I upgrade or downgrade workspace seats mid-cycle?",
        "answer": "Workspace administrators can adjust seats anytime under **Settings > Billing > Seats**. Added seats are prorated to the remaining days in your billing cycle; removed seats generate account credit applied to your next invoice.\n\n> *Sample Template Data: SaaS Support Pack*",
        "keywords": ["seats", "upgrade", "downgrade", "prorated", "billing", "invoice"],
        "variations": [
            "How are prorated seat charges calculated?",
            "Can I add or remove team members mid month?",
        ],
        "source": "SaaS Support Template — Billing (Sample Data)",
        "is_demo": True,
        "is_verified": False,
        "language": "en",
    },
    {
        "id": "saas-02",
        "category": "Account & Billing",
        "question": "What happens if an invoice payment fails?",
        "answer": "Failed card charges automatically retry **3 times over 7 days**. Workspace admins receive email alerts before any service restriction occurs, and workspaces retain read-only export access during grace periods.\n\n> *Sample Template Data: SaaS Support Pack*",
        "keywords": ["failed payment", "invoice", "retry", "card declined", "grace period"],
        "variations": [
            "My credit card declined what happens to my workspace?",
            "How many times do you retry failed subscription payments?",
        ],
        "source": "SaaS Support Template — Billing (Sample Data)",
        "is_demo": True,
        "is_verified": False,
        "language": "en",
    },
    {
        "id": "saas-03",
        "category": "Security & SSO",
        "question": "How do I configure SAML 2.0 Single Sign-On with Okta or Google Workspace?",
        "answer": "Navigate to **Admin > Security > SAML SSO**, copy the ACS URL and Entity ID into your IdP (Okta, Entra ID, or Google Workspace), and upload your IdP XML metadata. Enable *Enforce SSO* once at least two backup owner keys are saved.\n\n> *Sample Template Data: SaaS Support Pack*",
        "keywords": ["saml", "sso", "okta", "google workspace", "entra", "single sign on"],
        "variations": [
            "How to set up Okta SSO?",
            "Steps to enable SAML single sign-on",
        ],
        "source": "SaaS Support Template — Security (Sample Data)",
        "is_demo": True,
        "is_verified": False,
        "language": "en",
    },
    {
        "id": "saas-04",
        "category": "Security & SSO",
        "question": "Can we export compliance audit logs automatically?",
        "answer": "Yes. Enterprise workspaces stream tamper-evident JSON audit logs to Amazon S3, Datadog, or via the `/v1/audit-logs` REST endpoint with 365-day retention.\n\n> *Sample Template Data: SaaS Support Pack*",
        "keywords": ["audit logs", "siem", "s3", "datadog", "compliance", "export"],
        "variations": [
            "How long are security audit events retained?",
            "Stream audit logs to S3 or Datadog",
        ],
        "source": "SaaS Support Template — Security (Sample Data)",
        "is_demo": True,
        "is_verified": False,
        "language": "en",
    },
    {
        "id": "saas-05",
        "category": "API & Webhooks",
        "question": "What are the REST API rate limits and how are bursts handled?",
        "answer": "Standard workspaces allow **600 requests/minute** per API key using a token bucket algorithm. Exceeding the limit returns HTTP `429 Too Many Requests` with a `Retry-After` header.\n\n> *Sample Template Data: SaaS Support Pack*",
        "keywords": ["rate limit", "429", "api", "throttle", "requests per minute"],
        "variations": [
            "Why am I getting HTTP 429 from the API?",
            "How many API calls per minute are allowed?",
        ],
        "source": "SaaS Support Template — Developer Docs (Sample Data)",
        "is_demo": True,
        "is_verified": False,
        "language": "en",
    },
    {
        "id": "saas-06",
        "category": "API & Webhooks",
        "question": "How do I verify HMAC signatures on incoming webhooks?",
        "answer": "Each webhook request includes an `X-Signature-256` header computed using HMAC-SHA256 over `timestamp + '.' + raw_body` with your endpoint signing secret. Always compare digests using constant-time comparison.\n\n> *Sample Template Data: SaaS Support Pack*",
        "keywords": ["webhook", "hmac", "signature", "security", "verify", "sha256"],
        "variations": [
            "How to validate webhook payload authenticity?",
            "Webhook X-Signature-256 verification guide",
        ],
        "source": "SaaS Support Template — Developer Docs (Sample Data)",
        "is_demo": True,
        "is_verified": False,
        "language": "en",
    },
]

KNOWLEDGE_PACKS = {
    "university_demo": {
        "id": "university_demo",
        "name": "Aurelia University Assistance (Demo)",
        "description": "112 comprehensive FAQs across Admissions, Academics, Examinations, Scholarships, Internships, Placements, Campus Facilities, and Student Services.",
        "categories": CATEGORIES_SEED,
        "faqs": UNIVERSITY_FAQS,
    },
    "saas_support_demo": {
        "id": "saas_support_demo",
        "name": "Cloud SaaS Customer Support (Starter Pack)",
        "description": "Compact demonstration pack showing Quill's domain-agnostic knowledge base replaceability for B2B software support.",
        "categories": SAAS_SUPPORT_CATEGORIES,
        "faqs": SAAS_SUPPORT_FAQS,
    },
}
