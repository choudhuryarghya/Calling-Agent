"""
Hardcoded Frostrek LLP company data.
Used by the LangGraph agent to answer company-related questions.
"""

COMPANY_INFO = {
    "name": "Frostrek LLP",
    "llpin": "AAW-5223",
    "founded": "March 26, 2021",
    "location": (
        "Flat No. 503, Barberry Tower, Omaxe Forest Spa, "
        "Surajkund Road, Sector 43, Faridabad, Haryana 121006"
    ),
    "email": "contact@frostrek.com",
    "founders": [
        {"name": "Akash Mittal", "role": "Founder"},
        {"name": "Rashmi Mittal", "role": "Partner"},
    ],
    "industry": "Engineering & Technology Solutions",
    "services": [
        {
            "name": "Engineering Components Supply",
            "description": "Supply of precision engineering components for manufacturing and industrial applications.",
        },
        {
            "name": "E-Commerce Solutions",
            "description": "End-to-end e-commerce platform development, integration, and management.",
        },
        {
            "name": "AI & IT Solutions",
            "description": "AI-powered automation, custom software development, and IT infrastructure services.",
        },
        {
            "name": "Technology Consulting",
            "description": "Strategic technology consulting to drive digital transformation and business growth.",
        },
    ],
    "usps": [
        "4+ years of experience, based in Faridabad, Haryana",
        "Serving pan-India clients across industries",
        "AI-powered, end-to-end delivery model",
    ],
    "target_audience": "SMBs, manufacturers, startups, pan-India",
}

FAQS = [
    {
        "question": "What does Frostrek do?",
        "answer": (
            "Frostrek LLP provides Engineering Components Supply, E-Commerce Solutions, "
            "AI & IT Solutions, and Technology Consulting services."
        ),
    },
    {
        "question": "Where are you located?",
        "answer": "We are based in Faridabad, Haryana, and serve clients pan-India.",
    },
    {
        "question": "How long have you been in business?",
        "answer": "Frostrek LLP was founded in March 2021, giving us over 4 years of experience.",
    },
    {
        "question": "What is your pricing?",
        "answer": "Our team will share a customized quote based on your specific requirements.",
    },
    {
        "question": "Is Frostrek a registered company?",
        "answer": (
            "Yes, Frostrek is a registered LLP with LLPIN AAW-5223 under the "
            "Ministry of Corporate Affairs, India."
        ),
    },
]


def get_company_context() -> str:
    """Return a formatted string of all company information for LLM context."""
    services_text = "\n".join(
        f"  - {s['name']}: {s['description']}" for s in COMPANY_INFO["services"]
    )
    usps_text = "\n".join(f"  - {u}" for u in COMPANY_INFO["usps"])
    founders_text = ", ".join(
        f"{f['name']} ({f['role']})" for f in COMPANY_INFO["founders"]
    )
    faqs_text = "\n".join(f"  Q: {f['question']}\n  A: {f['answer']}" for f in FAQS)

    return f"""
Company: {COMPANY_INFO['name']}
LLPIN: {COMPANY_INFO['llpin']}
Founded: {COMPANY_INFO['founded']}
Location: {COMPANY_INFO['location']}
Email: {COMPANY_INFO['email']}
Founders: {founders_text}
Industry: {COMPANY_INFO['industry']}

Services:
{services_text}

USPs:
{usps_text}

Target Audience: {COMPANY_INFO['target_audience']}

FAQs:
{faqs_text}
""".strip()
