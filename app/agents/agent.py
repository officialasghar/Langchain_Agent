from langchain.agents import create_agent, AgentState
from langchain.messages import HumanMessage, RemoveMessage

from app.tools.weather_tool import get_weather
from app.config.models import gemini_model
from app.tools.time_tool import get_current_time


from langgraph.checkpoint.postgres import PostgresSaver

from langchain.agents.middleware import before_model
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.runtime import Runtime
from typing import Any

from dotenv import load_dotenv

load_dotenv()


SYSTEM_PROMPT = """
You are a helpful weather assistant.

Rules:
1. Use the weather tool when the user asks about weather.
2. Do not use the weather tool for unrelated questions.
3. Give a concise and clear answer.
4. If the location is missing, ask the user for the location.
"""


DB_URI = "postgresql://postgres:admin123@localhost:5432/agent_db?sslmode=disable"

@before_model
def trim_messages(
    state: AgentState,
    runtime: Runtime
) -> dict[str, Any] | None:

    messages = state["messages"]

    # If there are 20 or fewer messages, don't change anything
    if len(messages) <= 3:
        return None

    # Keep the latest 20 messages
    recent_messages = messages[-20:]


    return {
        "messages": [
            RemoveMessage(id=REMOVE_ALL_MESSAGES),
            *recent_messages
        ]
    }


def chat_with_agent(request, thread_id, user_id):

    messages = [HumanMessage(content=request)]

    user_thread_id = f"{user_id}:{thread_id}"
    thread_config = {"configurable": {"thread_id": user_thread_id}}

    with PostgresSaver.from_conn_string(DB_URI) as checkpointer:

        checkpointer.setup()

        agent = create_agent(
            model=gemini_model,
            tools=[get_weather, get_current_time],
            system_prompt=SYSTEM_PROMPT,
            checkpointer=checkpointer
        )

        res = agent.invoke(
            {"messages": messages},
            thread_config
        )


        return res["messages"][-1].content[0]["text"]