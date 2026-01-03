# Task-Managing AI Agent

An autonomous Task-Managing AI Agent that accepts high-level goals, breaks them into smaller tasks, prioritizes them, executes step-by-step, evaluates progress, and updates task status automatically until the goal is achieved.

## Features

- **Autonomous Operation**: Agent operates independently without constant user input
- **Task Planning**: Breaks complex goals into actionable tasks
- **Prioritization**: Assigns priority levels (High/Medium/Low) to tasks
- **Execution**: Executes tasks systematically with status tracking
- **Evaluation**: Evaluates task completion and goal achievement
- **Memory**: Maintains task history and execution logs
- **Web Interface**: Streamlit-based UI for interaction
- **LLM Integration**: Uses Gemini API for intelligent task management

## Architecture

The system follows the PLAN → EXECUTE → EVALUATE → UPDATE TASK LIST → CONTINUE loop:

1. **Plan**: Breaks the goal into smaller, actionable tasks
2. **Execute**: Performs the highest priority pending task
3. **Evaluate**: Assesses the result and determines if the task was successful
4. **Update**: Updates task status and checks if the overall goal is achieved
5. **Continue**: Repeats the cycle until the goal is achieved

## Tech Stack

- **Language**: Python
- **Framework**: Streamlit (UI)
- **Agent Logic**: Custom agent loop
- **LLM**: Google Gemini API
- **Storage**: SQLite database
- **Environment**: .env for configuration

## Project Structure

```
/task_agent/
│── main.py                 # Streamlit UI
│── agent.py               # Main agent orchestrator
│── planner.py             # Task planning module
│── executor.py            # Task execution module
│── evaluator.py           # Task evaluation module
│── database.py            # SQLite database management
│── prompts.py             # System prompts for LLM
│── requirements.txt       # Python dependencies
│── .env.example          # Environment variable example
│── README.md             # Project documentation
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd task_agent
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
```

5. Add your Gemini API key to the `.env` file:
```
GEMINI_API_KEY=your_actual_api_key_here
```

## Usage

1. Run the Streamlit application:
```bash
streamlit run main.py
```

2. Open your browser to the URL shown in the terminal (typically `http://localhost:8501`)

3. Enter your high-level goal in the input field

4. Click "Start Agent" to begin the task management process

5. Monitor the task list and execution logs in real-time

6. The agent will automatically work through tasks until the goal is achieved

## Configuration

- `GEMINI_API_KEY`: Your Google Gemini API key (required for LLM functionality)
- `DB_PATH`: Path to the SQLite database (optional, defaults to `task_agent.db`)

## How It Works

1. **Goal Input**: User provides a high-level goal
2. **Task Planning**: Agent breaks the goal into smaller, actionable tasks with priorities
3. **Task Execution**: Agent executes the highest priority pending task
4. **Evaluation**: Agent evaluates the result of each task
5. **Progress Check**: Agent determines if the overall goal has been achieved
6. **Iteration**: Process repeats until the goal is achieved or stopped by the user

## Error Handling

- If the Gemini API is unavailable, the agent falls back to simple heuristic-based task management
- Failed tasks are evaluated and potentially revised rather than abandoned
- Execution logs maintain a complete history of all operations

## License

This project is available as-is without any warranty or license restrictions.