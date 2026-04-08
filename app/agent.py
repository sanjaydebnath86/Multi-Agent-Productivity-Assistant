from google.adk.agents import LlmAgent
from app.agents.task_agent import handle_task
from app.agents.calendar_agent import handle_calendar
from app.agents.notes_agent import handle_notes

def coordinator_tool(user_input: str) -> str:
    text = user_input.lower()

    if any(w in text for w in ["task", "todo", "reminder"]):
        return handle_task(user_input)

    elif any(w in text for w in ["event", "meeting", "calendar"]):
        return handle_calendar(user_input)

    elif "note" in text:
        return handle_notes(user_input)

    return "❌ I don't know how to handle that yet."

root_agent = LlmAgent(
    name="smartlife_agent",
    #model="gemini-3-flash-preview",
    model="gemini-2.5-flash",
    instruction="Use coordinator_tool for everything.",
    tools=[coordinator_tool],
)

def get_root_agent():
    return root_agent