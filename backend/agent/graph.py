from langgraph.graph import StateGraph, END
from agent.state import CRMState
from agent.nodes import (
    parse_intent_node,
    generate_sql_node,
    repair_sql_node,
    retrieve_data_node,
    score_leads_node,
    generate_messages_node
)

# 1. Initialize the Graph with our State definition
workflow = StateGraph(CRMState)

# 2. Add all our nodes to the graph
workflow.add_node("parse_intent", parse_intent_node)
workflow.add_node("generate_sql", generate_sql_node)
workflow.add_node("repair_sql", repair_sql_node)
workflow.add_node("retrieve_data", retrieve_data_node)
workflow.add_node("score_leads", score_leads_node)
workflow.add_node("generate_messages", generate_messages_node)

# 3. Define the standard flow (Edges)
workflow.set_entry_point("parse_intent")
workflow.add_edge("parse_intent", "generate_sql")
workflow.add_edge("generate_sql", "retrieve_data")

# 4. Define Conditional Routing after Data Retrieval
def route_after_retrieval(state: CRMState) -> str:
    """
    Checks if data retrieval was successful. 
    If there are errors or no data, we end the workflow early to prevent crashes.
    """
    if state.get("errors"):
        if not state.get("sql_repair_attempted"):
            return "repair_sql"
        return END
    if not state.get("raw_customer_data"):
        return END
    return "score_leads"

# Add the conditional edge
workflow.add_conditional_edges(
    "retrieve_data",
    route_after_retrieval,
    {
        "repair_sql": "repair_sql",
        "score_leads": "score_leads",
        END: END
    }
)

# 5. Finish the flow
workflow.add_edge("repair_sql", "retrieve_data")
workflow.add_edge("score_leads", "generate_messages")
workflow.add_edge("generate_messages", END)

# 6. Compile the graph into a runnable application
crm_agent_app = workflow.compile()
