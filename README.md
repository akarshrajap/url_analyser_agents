# URL Analyser (`openai-agents`)

A simple Python project that fetches JSON user records from a URL using the **OpenAI Agents SDK** (`openai-agents`) and returns a structured summary with **Pydantic**.

---

## Project Structure

```text
url_analyser_openiagents/
├── app.py      # Agent, tool, output schema, and runner
├── .env        # Stores OPENAI_API_KEY (keep this private)
└── README.md   # Documentation and setup instructions
```

---

## Code Architecture

```text
.env (OPENAI_API_KEY)
   ↓
Runner.run_sync(agent, prompt)
   ↓
Agent ("URL Analyser", gpt-4o-mini)
   ├── calls ──► fetch_users(url) ──► requests.get(url, timeout=15) ──► JSON API
   └── returns ──► UsersAnalysis (Pydantic model)
   ↓
print(report.model_dump_json(indent=2))
```

| Part | Role |
| --- | --- |
| `load_dotenv()` | Loads `OPENAI_API_KEY` from `.env`. |
| `UsersAnalysis` | Pydantic model defining the structured output fields. |
| `fetch_users(url)` | `@function_tool` that fetches JSON data from a URL. |
| `agent` | Configures the model (`gpt-4o-mini`), instructions, tool, and output schema. |
| `Runner.run_sync(...)` | Runs the agent loop and prints the final JSON report. |

---

## Code Explanation

### 1. Imports & Environment Setup
```python
import requests
from agents import Agent, Runner, function_tool
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()
```
Loads environment variables (such as `OPENAI_API_KEY`) from `.env` before running the agent.

### 2. Output Schema (`UsersAnalysis`)
```python
class UsersAnalysis(BaseModel):
    total_users: int
    email_domains: list[str]
    cities: list[str]
    companies: list[str]
    key_observations: list[str]
```
Defines the exact JSON structure the agent must return.

### 3. Tool (`fetch_users`)
```python
@function_tool
def fetch_users(url: str) -> dict:
    """Fetch JSON user records from a URL."""
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    data = response.json()
    return data if isinstance(data, dict) else {"users": data}
```
Fetches JSON from the requested URL (15s timeout), raises an error on bad HTTP status codes, and wraps list responses in `{"users": data}` to match the `dict` return type.

### 4. Agent & Runner
```python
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
```
Runs the agent synchronously, validates the response into `UsersAnalysis`, and prints it as formatted JSON.

---

## Initialization Steps (with `venv`)

### Prerequisites
- Python **3.10+**
- An **OpenAI API key** (`OPENAI_API_KEY`)

### 1. Create a virtual environment
```bash
python -m venv .venv
```

### 2. Activate the virtual environment

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

### 3. Install dependencies
```bash
python -m pip install --upgrade pip
pip install openai-agents pydantic requests python-dotenv
```

### 4. Add your API key to `.env`
Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your-api-key-here
```

### 5. Run the script
```bash
python app.py
```
