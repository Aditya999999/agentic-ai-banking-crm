from langchain_core.tools import tool
from core.database import execute_read_only_query
import json

@tool
def query_database_tool(sql_query: str) -> str:
    """
    Executes a read-only SQL SELECT query against the PostgreSQL banking database.
    Use this tool to retrieve customer profiles, account balances, and transaction history.
    
    CRITICAL DATABASE SCHEMA:
    - customers (customer_id, name, age, credit_score, employment_status, annual_income)
    - accounts (account_id, customer_id, account_type, current_balance)
    - transactions (transaction_id, account_id, transaction_date, amount, transaction_type, category)
    
    Returns the results as a JSON string.
    """
    try:
        # We call the helper function from core/database.py
        results = execute_read_only_query(sql_query)
        
        # We must serialize datetime/date objects to strings for JSON
        return json.dumps(results, default=str) 
    except Exception as e:
        # Returning the error allows the LLM to read the error and potentially fix its SQL
        return f"Error executing query: {str(e)}"

# We group our tools into a list so we can easily bind them to the LLM later
agent_tools = [query_database_tool]