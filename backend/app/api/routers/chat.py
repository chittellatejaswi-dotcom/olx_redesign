from fastapi import APIRouter

from app.api.deps import ContainerDep
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("")
def chat(body: ChatRequest, container: ContainerDep) -> ChatResponse:
    return container.chat.reply(body.message)
