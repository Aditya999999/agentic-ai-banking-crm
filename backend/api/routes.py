from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from api.demo import build_demo_response
from agent.graph import crm_agent_app

router = APIRouter()

class QueryRequest(BaseModel):
    query: str
    use_demo_data: bool = False

class QueryResponse(BaseModel):
    extracted_criteria: dict | None = None
    scored_customers: list | None = None
    messages: list | None = None
    errors: str | None = None
    demo_mode: bool = False

@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Agentic CRM Backend"}

@router.post("/process-query", response_model=QueryResponse)
async def process_rm_query(request: QueryRequest):
    """
    Receives the natural language query from the frontend and invokes the LangGraph agent.
    """
    try:
        if request.use_demo_data:
            return QueryResponse(**build_demo_response(request.query))

        # Initial state payload
        initial_state = {"rm_query": request.query}
        
        # Invoke the LangGraph workflow
        # In a production app with long wait times, you might use .astream() 
        # to stream chunks to the frontend, but .invoke() is fine for this demo.
        final_state = crm_agent_app.invoke(initial_state)
        
        return QueryResponse(
            extracted_criteria=final_state.get("extracted_criteria"),
            scored_customers=final_state.get("scored_customers"),
            messages=final_state.get("final_outreach_messages"),
            errors=final_state.get("errors"),
            demo_mode=False
        )
        
    except Exception as e:
        warning = f"Live agent failed; showing deterministic demo fallback. Cause: {str(e)}"
        try:
            return QueryResponse(**build_demo_response(request.query, warning))
        except Exception:
            raise HTTPException(status_code=500, detail=str(e))
