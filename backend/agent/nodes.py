import json
import logging

from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq

from agent.state import CRMState
from agent.tools import query_database_tool
from core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

llm = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model_name="llama-3.3-70b-versatile",
    temperature=0,
)


def parse_intent_node(state: CRMState) -> dict:
    """Extract structured criteria from the RM's natural language query."""
    logger.info("--- PARSING INTENT ---")
    query = state["rm_query"]

    prompt = PromptTemplate.from_template(
        """You are a banking AI assistant. Extract the search criteria from the Relationship Manager's query.
        Query: {query}

        Return ONLY a valid JSON object with the following keys:
        - product: The banking product mentioned, such as "personal loan", "credit card", "fixed deposit", "home loan", or "wealth advisory".
        - timeframe: The timeframe mentioned, such as "this month", "recent", "next quarter", or null.
        - target_demographic: Any specific customer details mentioned, such as "high-value", "salary customers", "young professionals", or null.
        """
    )

    chain = prompt | llm
    response = chain.invoke({"query": query})

    try:
        content = response.content.replace("```json", "").replace("```", "").strip()
        criteria = json.loads(content)
        return {"extracted_criteria": criteria}
    except Exception as e:
        return {"errors": f"Failed to parse intent: {str(e)}"}


def generate_sql_node(state: CRMState) -> dict:
    """Generate a read-only PostgreSQL query from the parsed criteria."""
    logger.info("--- GENERATING SQL ---")
    criteria = state.get("extracted_criteria", {})

    prompt = PromptTemplate.from_template(
        """You are an expert PostgreSQL developer. Generate a read-only SQL query to find candidates based on this criteria: {criteria}.

        SCHEMA (STRICTLY ENFORCED):
        - customers (customer_id, name, age, credit_score, employment_status, annual_income)
        - accounts (account_id, customer_id, account_type, current_balance)
        - transactions (transaction_id, account_id, transaction_date, amount, transaction_type, category)

        Rules:
        - Return ONLY the SQL query. No markdown formatting, no explanations.
        - NEVER invent columns.
        - You MUST SELECT c.customer_id, c.name, c.age, c.credit_score, c.employment_status, c.annual_income.
        - Also SELECT at least one useful account or transaction signal when available, such as current_balance, recent_spend, or recent_credit.
        - If you use SELECT DISTINCT, any column in your ORDER BY clause MUST be included in your SELECT list.
        - Always join transactions using accounts.account_id = transactions.account_id. NEVER join transactions.account_id directly to customers.customer_id.
        - For "this month" or "recent", prefer transaction_date >= CURRENT_DATE - INTERVAL '30 days'.
        - We are looking for candidates TO PITCH a product to. Do NOT filter customers by already owning that target product.
        - Prefer high-value users: credit_score > 700, annual_income > 50000, or meaningful balances/recent credits.
        - Limit the result to the best 10 candidates.
        """
    )

    chain = prompt | llm
    sql_query = chain.invoke({"criteria": json.dumps(criteria)}).content.strip()
    sql_query = sql_query.replace("```sql", "").replace("```", "").strip()

    return {"sql_query": sql_query, "sql_repair_attempted": False, "db_error": None, "errors": None}


def repair_sql_node(state: CRMState) -> dict:
    """Repair a failed SQL query once using the database error as feedback."""
    logger.info("--- REPAIRING SQL ---")
    criteria = state.get("extracted_criteria", {})
    failed_sql = state.get("sql_query", "")
    db_error = state.get("db_error") or state.get("errors") or "Unknown database error"

    prompt = PromptTemplate.from_template(
        """You are repairing a PostgreSQL SELECT query for a banking CRM agent.

        Criteria: {criteria}
        Failed SQL: {failed_sql}
        Database error: {db_error}

        SCHEMA:
        - customers (customer_id, name, age, credit_score, employment_status, annual_income)
        - accounts (account_id, customer_id, account_type, current_balance)
        - transactions (transaction_id, account_id, transaction_date, amount, transaction_type, category)

        Repair rules:
        - Return ONLY one corrected read-only SELECT query.
        - Do not include markdown or explanations.
        - Do not invent columns.
        - Always join transactions through accounts.account_id.
        - SELECT c.customer_id, c.name, c.age, c.credit_score, c.employment_status, c.annual_income.
        - Include useful account/transaction signals with aggregates when joins can duplicate customers.
        - Group by selected customer columns when using aggregates.
        - Limit to 10 rows.
        """
    )

    chain = prompt | llm
    repaired_sql = chain.invoke(
        {
            "criteria": json.dumps(criteria),
            "failed_sql": failed_sql,
            "db_error": db_error,
        }
    ).content.strip()
    repaired_sql = repaired_sql.replace("```sql", "").replace("```", "").strip()

    return {
        "sql_query": repaired_sql,
        "sql_repair_attempted": True,
        "db_error": None,
        "errors": None,
    }


def retrieve_data_node(state: CRMState) -> dict:
    """Execute the generated SQL query through the database tool."""
    logger.info("--- RETRIEVING DATA ---")
    sql_query = state.get("sql_query")

    if not sql_query:
        return {"errors": "No SQL query generated."}

    raw_data_str = query_database_tool.invoke(sql_query)

    try:
        raw_data = json.loads(raw_data_str)
        if isinstance(raw_data, dict) and "error" in raw_data:
            error = f"Database Execution Error: {raw_data['error']}"
            return {"errors": error, "db_error": error}
        return {"raw_customer_data": raw_data, "errors": None, "db_error": None}
    except Exception as e:
        error = f"Failed to parse database output: {raw_data_str}. Parser error: {str(e)}"
        return {"errors": error, "db_error": error}


def score_leads_node(state: CRMState) -> dict:
    """Estimate conversion likelihood using transparent heuristics."""
    logger.info("--- SCORING LEADS ---")
    raw_data = state.get("raw_customer_data", [])
    criteria = state.get("extracted_criteria", {})

    if not raw_data:
        return {"errors": "No data fetched from database."}

    scored_by_customer = {}
    for customer in raw_data:
        score = 45
        reason_codes = []

        try:
            credit_score = int(customer.get("credit_score", 0) or 0)
            annual_income = float(customer.get("annual_income", 0) or 0)
            current_balance = float(customer.get("current_balance", 0) or 0)
        except (ValueError, TypeError):
            credit_score = 0
            annual_income = 0
            current_balance = 0

        if credit_score >= 760:
            score += 25
            reason_codes.append("Excellent credit score")
        elif credit_score >= 700:
            score += 15
            reason_codes.append("Good credit score")

        if annual_income >= 100000:
            score += 20
            reason_codes.append("Premium annual income")
        elif annual_income >= 60000:
            score += 12
            reason_codes.append("Strong annual income")

        if current_balance >= 25000:
            score += 10
            reason_codes.append("High account balance")

        customer["conversion_probability"] = min(score, 100)
        customer["recommended_product"] = criteria.get("product") or "general banking"
        customer["reason_codes"] = reason_codes or ["Meets baseline CRM targeting criteria"]

        if score >= 65:
            customer_key = customer.get("customer_id") or customer.get("name")
            existing = scored_by_customer.get(customer_key)

            if not existing:
                scored_by_customer[customer_key] = customer
                continue

            existing_balance = float(existing.get("current_balance", 0) or 0)
            if current_balance > existing_balance:
                existing["current_balance"] = current_balance
                existing["reason_codes"] = sorted(
                    set(existing.get("reason_codes", []) + customer.get("reason_codes", []))
                )

            if customer["conversion_probability"] > existing["conversion_probability"]:
                scored_by_customer[customer_key] = {
                    **existing,
                    **customer,
                    "current_balance": max(existing_balance, current_balance),
                    "reason_codes": sorted(
                        set(existing.get("reason_codes", []) + customer.get("reason_codes", []))
                    ),
                }

    scored_customers = sorted(
        scored_by_customer.values(),
        key=lambda x: x["conversion_probability"],
        reverse=True,
    )
    # Log top 5 scored customers for debugging and verification
    logger.info(f"Top scored customers: {[c['name'] for c in scored_customers[:5]]}") 

    return {"scored_customers": scored_customers}


def _product_offer(customer: dict, product: str) -> dict:
    """Build a product-specific offer summary for compliant outreach."""
    normalized_product = (product or "personal loan").lower()
    annual_income = float(customer.get("annual_income", 0) or 0)
    current_balance = float(customer.get("current_balance", 0) or 0)

    if "credit card" in normalized_product:
        limit = min(max(annual_income * 0.20, 2500), 30000)
        return {
            "product": "premium credit card",
            "headline": f"pre-approved premium credit card with a limit up to ${limit:,.0f}",
            "benefits": [
                "reward points on everyday spends",
                "travel and lounge benefits where eligible",
                "quick digital issuance with minimal documentation",
            ],
        }

    if "deposit" in normalized_product or "fd" in normalized_product or "fixed" in normalized_product:
        amount = max(min(current_balance * 0.40, 50000), 5000)
        return {
            "product": "fixed deposit",
            "headline": f"fixed deposit option starting around ${amount:,.0f}",
            "benefits": [
                "stable returns with flexible tenure choices",
                "easy booking from your existing account balance",
                "priority support from your Relationship Manager",
            ],
        }

    if "wealth" in normalized_product or "investment" in normalized_product or "mutual" in normalized_product:
        amount = max(min(annual_income * 0.15, 75000), 10000)
        return {
            "product": "wealth advisory plan",
            "headline": f"personalized wealth advisory plan for an investable amount of ${amount:,.0f}",
            "benefits": [
                "portfolio review aligned to your risk profile",
                "goal-based investment recommendations",
                "dedicated advisory follow-up from the bank",
            ],
        }

    if "home" in normalized_product:
        amount = min(max(annual_income * 2.5, 50000), 500000)
        return {
            "product": "home loan",
            "headline": f"home loan eligibility estimate up to ${amount:,.0f}",
            "benefits": [
                "competitive interest-rate options",
                "guided documentation and eligibility review",
                "flexible repayment tenure choices",
            ],
        }

    amount = min(max(annual_income * 0.30, 5000), 50000)
    return {
        "product": "personal loan",
        "headline": f"pre-approved personal loan of ${amount:,.0f}",
        "benefits": [
            "competitive rate starting at 12.5% p.a.",
            "minimal documentation for eligible customers",
            "fast disbursal after final bank approval",
        ],
    }


def generate_messages_node(state: CRMState) -> dict:
    """Generate personalized WhatsApp outreach messages."""
    logger.info("--- GENERATING OUTREACH MESSAGES ---")
    scored_customers = state.get("scored_customers", [])
    criteria = state.get("extracted_criteria", {})

    if not scored_customers:
        return {"final_outreach_messages": []}

    messages = []
    for customer in scored_customers:
        full_name = customer.get("name", "Valued Customer")
        customer_name = full_name.split()[0]

        try:
            annual_income = float(customer.get("annual_income", 0) or 0)
            credit_score = int(customer.get("credit_score", 0) or 0)
        except (ValueError, TypeError):
            annual_income = 0
            credit_score = 0

        offer = _product_offer(customer, criteria.get("product") or customer.get("recommended_product"))
        benefits = "\n".join(f"- {benefit}" for benefit in offer["benefits"])

        profile_reason = "strong banking profile"
        if annual_income >= 100000:
            profile_reason = "premium income profile and consistent relationship with us"
        elif credit_score >= 750:
            profile_reason = "excellent credit discipline"

        final_message = f"""Hi {customer_name},

This is your Relationship Manager from [Bank Name]. Based on your {profile_reason}, you may be eligible for a {offer["headline"]}.

Key benefits:
{benefits}

This is subject to final eligibility and bank approval. Would you like me to schedule a quick call or share the next steps on WhatsApp?

Regards,
Your Relationship Manager
[Bank Name]"""

        messages.append(
            {
                "customer_name": full_name,
                "product": offer["product"],
                "whatsapp_message": final_message,
            }
        )
    # Logging the names of the top outreach messages for debugging and verification
    logger.info(f"Top outreach messages: {[m['customer_name'] for m in messages[:5]]}") 

    return {"final_outreach_messages": messages}
