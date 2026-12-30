from fastapi import APIRouter

from api.schemas.chat import ChatRequest, ChatResponse
from src.support_agent import support_graph

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    result = support_graph.invoke({
        "customer_id": request.customer_id,
        "customer_message": request.customer_message
    })

    return ChatResponse(
        response=result.get("response", "No response generated.")
    )