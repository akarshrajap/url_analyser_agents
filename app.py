import requests
from agents import Agent, Runner, function_tool
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()


class UsersAnalysis(BaseModel):
    total_users: int
    email_domains: list[str]
    cities: list[str]
    companies: list[str]
    key_observations: list[str]


@function_tool
def fetch_users(url: str) -> dict:
    """Fetch JSON user records from a URL."""
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, dict) else {"users": data}


agent = Agent(
    name="URL Analyser",
    model="gpt-4o-mini",
    instructions=(
        "Fetch users with `fetch_users` once and analyze the returned records. "
        "If the tool fails, do not retry repeatedly."
    ),
    tools=[fetch_users],
    output_type=UsersAnalysis,
)

result = Runner.run_sync(
    agent,
    "Analyze users from https://jsonplaceholder.typicode.com/users",
)
report = result.final_output  # UsersAnalysis instance
print(report.model_dump_json(indent=2))