import asyncio
from dotenv import load_dotenv
import os
from agents import Agent, ModelSettings, Runner
from agents.extensions.models.litellm_model import LitellmModel
from agents.mcp import MCPServerStdio
from datetime import datetime
from rich.console import Console
from rich.markdown import Markdown


load_dotenv()

OPENROUTER_KEY = os.getenv("OPENROUTER_KEY")
MODEL_NAME = "openai/gpt-oss-20b:free"
BASE_URL = "https://openrouter.ai/api/v1/"
REASONING_ENABLED = True
TIMEZONE_OFFSET = "+03:00"


litellm_model = LitellmModel(
    model='openrouter/' + MODEL_NAME,
    base_url=BASE_URL,
    api_key=OPENROUTER_KEY,
)

settings = ModelSettings(extra_body={"reasoning": {"enabled": REASONING_ENABLED}})


async def main():
    date_agent = Agent(
        name="Date Validator",
        instructions=(
            f"Now is {datetime.now()}\n"
            "Check if task has specific date/time.\n"
            "If NO date: ask ONE question like 'When would you like to do this?'\n"
            "If YES: convert to ISO 8601 format using today as reference. Output EXACTLY:\n"
            "'DATE CONFIRMED: [task] | YYYY-MM-DD HH:MM:SS\n"
            "Example: 'DATE CONFIRMED: Prepare slides | 2025-12-10 14:00:00'"
        ),
        model=litellm_model,
        model_settings=settings,
    )
    user_task = input("\n Enter your task: ") 
    print()
    conversation = f"Task: {user_task}"

    task_description = user_task
    start_time = None
    
    while True:
        result = await Runner.run(date_agent, conversation)
        output = result.final_output.strip()
        
        if "DATE CONFIRMED:" in output:
            parts = output.split("|")
            task_description = parts[0].replace("DATE CONFIRMED:", "").strip()
            start_time = parts[1].strip()
            print(f"Date confirmed: {task_description} at {start_time})\n")
            break
        else:
            print(f"{output}")
            clarification = input("Your answer: ")
            conversation += f"\nUser: {clarification}"
    
    breakdown_agent = Agent(
        name="Breakdown Agent",
        instructions=(
            "Decompose the following task into a numbered to-do list with time estimates. "
            f"Assume today is {datetime.now()}. Be specific and actionable."
        ),
        model=litellm_model,
        model_settings=settings,
    )
    breakdown_result = await Runner.run(breakdown_agent, f"Break down: {user_task}")
    print("Breakdown:", breakdown_result)

    async with MCPServerStdio(
        name="Calendar MCP Server",
        params={
            "command": "python",
            "args": [os.path.abspath("calendar-mcp/run_server.py")],
            "cwd": os.path.abspath("calendar-mcp"),
            "env": {"PYTHONIOENCODING": "utf-8"},
        },
    ) as cal_server:
        print("Waiting for Calendar MCP Server to start...")
        await asyncio.sleep(7)
        calendar_agent = Agent(
            name="Calendar Manager",
            instructions=(
                "Schedule the user's task in Google Calendar using these steps:\n"
                "1. Extract the requested date/time from the task description.\n"
                "- Timestamps MUST include {TIMEZONE_OFFSET} offset\n"
                "If there is only date, then set time to 8am\n"
                "2. Call 'find_events' with time_min and time_max to check availability.\n"
                "3. If FREE: Call 'create_event' with calendar_id='primary', summary=(task breakdown), start_time=(ISO), end_time=(ISO+duration).\n"
                "4. If BUSY: Return 'CONFLICT' with the overlapping event time.\n"
                "Use ISO 8601 format for all timestamps (e.g., '2025-12-10T14:00:00').\n"
                "Return ONLY the calendar result: 'SCHEDULED: [time]' or 'CONFLICT: [time]'."
            ),
            mcp_servers=[cal_server],
            model=litellm_model,
            model_settings=settings,
        )
        calendar_result = await Runner.run(calendar_agent, f"Schedule this task: {user_task} at {start_time} \nTask breakdown: {breakdown_result}")
        print("Calendar:", calendar_result)

        summary_agent = Agent(
            name="Summary Agent",
            instructions="Combine the task breakdown and calendar status into a clear final answer.",
            model=litellm_model,
            model_settings=settings,
        )
        final_input = f"Breakdown: {breakdown_result}\nCalendar: {calendar_result}"
        final_result = await Runner.run(summary_agent, f"Summarize: {final_input}")
        console = Console()
        console.print("\n" + "="*60)
        console.print("[bold green]FINAL RESULT[/bold green]")
        console.print("="*60 + "\n")
        console.print(Markdown(final_result.final_output))

if __name__ == "__main__":
    asyncio.run(main())