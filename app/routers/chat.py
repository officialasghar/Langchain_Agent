from fastapi import APIRouter
from app.tools.weather_tool import get_weather
from langchain.messages import HumanMessage
from dotenv import load_dotenv
from app.agents.agent import chat_with_agent

load_dotenv()


router = APIRouter()


@router.post("/chat")
def chat(request: str, thread_id: str, user_id:str):

    return chat_with_agent(
        request=request,
        thread_id=thread_id,
        user_id=user_id
    )