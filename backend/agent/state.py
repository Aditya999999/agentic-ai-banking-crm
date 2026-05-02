from typing import TypedDict, List, Dict, Any, Optional

class CRMState(TypedDict):
    """
    Represents the state of our agentic workflow. 
    This state flows through the graph, being updated at each node.
    """
    # 1. Initial Input
    rm_query: str
    
    # 2. Parsed Intent
    extracted_criteria: Optional[Dict[str, Any]]
    
    # 3. Data Retrieval
    sql_query: Optional[str]
    sql_repair_attempted: Optional[bool]
    db_error: Optional[str]
    raw_customer_data: Optional[List[Dict[str, Any]]]
    
    # 4. Reasoning & Evaluation
    scored_customers: Optional[List[Dict[str, Any]]]
    
    # 5. Final Output
    final_outreach_messages: Optional[List[Dict[str, str]]]
    
    # Error Handling
    errors: Optional[str]
    
