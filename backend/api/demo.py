def infer_demo_product(query: str) -> str:
    normalized = query.lower()
    if "credit card" in normalized or "card" in normalized:
        return "credit card"
    if "fixed deposit" in normalized or "deposit" in normalized or "fd" in normalized:
        return "fixed deposit"
    if "wealth" in normalized or "investment" in normalized or "advisory" in normalized:
        return "wealth advisory"
    if "home loan" in normalized or "mortgage" in normalized:
        return "home loan"
    return "personal loan"


def product_message(product: str, customer_name: str, amount: str) -> tuple[str, str]:
    first_name = customer_name.split()[0]

    if product == "credit card":
        product_label = "premium credit card"
        headline = f"pre-approved premium credit card limit up to {amount}"
        benefits = [
            "reward points on everyday spends",
            "travel and lifestyle benefits where eligible",
            "quick digital issuance with minimal documentation",
        ]
    elif product == "fixed deposit":
        product_label = "fixed deposit"
        headline = f"fixed deposit option starting around {amount}"
        benefits = [
            "stable returns with flexible tenure choices",
            "easy booking from your existing account balance",
            "priority support from your Relationship Manager",
        ]
    elif product == "wealth advisory":
        product_label = "wealth advisory plan"
        headline = f"personalized wealth advisory plan for an investable amount of {amount}"
        benefits = [
            "portfolio review aligned to your risk profile",
            "goal-based investment recommendations",
            "dedicated advisory follow-up from the bank",
        ]
    elif product == "home loan":
        product_label = "home loan"
        headline = f"home loan eligibility estimate up to {amount}"
        benefits = [
            "competitive interest-rate options",
            "guided documentation and eligibility review",
            "flexible repayment tenure choices",
        ]
    else:
        product_label = "personal loan"
        headline = f"pre-approved personal loan of {amount}"
        benefits = [
            "competitive rate starting at 12.5% p.a.",
            "minimal documentation for eligible customers",
            "fast disbursal after final bank approval",
        ]

    benefit_text = "\n".join(f"- {benefit}" for benefit in benefits)
    message = f"""Hi {first_name},

This is your Relationship Manager from [Bank Name]. Based on your strong banking profile, you may be eligible for a {headline}.

Key benefits:
{benefit_text}

This is subject to final eligibility and bank approval. Would you like me to schedule a quick call or share the next steps on WhatsApp?

Regards,
Your Relationship Manager
[Bank Name]"""

    return product_label, message


def build_demo_response(query: str, warning: str | None = None) -> dict:
    product = infer_demo_product(query)
    demo_customers = [
        {
            "customer_id": 9001,
            "name": "Priya Raman",
            "age": 41,
            "credit_score": 810,
            "employment_status": "Employed",
            "annual_income": 155000,
            "current_balance": 82000,
            "conversion_probability": 100,
            "amount": "$46,500",
            "reason_codes": [
                "Excellent credit score",
                "Premium annual income",
                "High account balance",
            ],
        },
        {
            "customer_id": 9002,
            "name": "Alice Chen",
            "age": 34,
            "credit_score": 780,
            "employment_status": "Employed",
            "annual_income": 120000,
            "current_balance": 50000,
            "conversion_probability": 90,
            "amount": "$36,000",
            "reason_codes": [
                "Excellent credit score",
                "Premium annual income",
                "High account balance",
            ],
        },
        {
            "customer_id": 9003,
            "name": "Daniel Brooks",
            "age": 52,
            "credit_score": 735,
            "employment_status": "Business Owner",
            "annual_income": 95000,
            "current_balance": 46000,
            "conversion_probability": 82,
            "amount": "$28,500",
            "reason_codes": [
                "Good credit score",
                "Strong annual income",
                "High account balance",
            ],
        },
    ]

    messages = []
    for customer in demo_customers:
        product_label, message = product_message(product, customer["name"], customer["amount"])
        customer["recommended_product"] = product
        messages.append(
            {
                "customer_name": customer["name"],
                "product": product_label,
                "whatsapp_message": message,
            }
        )

    return {
        "extracted_criteria": {
            "product": product,
            "timeframe": "this month" if "month" in query.lower() else "recent",
            "target_demographic": "high-value customers",
        },
        "scored_customers": demo_customers,
        "messages": messages,
        "errors": warning,
        "demo_mode": True,
    }
