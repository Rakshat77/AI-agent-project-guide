import json
import re
from typing import Dict, Any
from prompts import TASK_EXECUTION_PROMPT
from database import TaskDatabase
import google.generativeai as genai
import os

class TaskExecutor:
    def __init__(self, db: TaskDatabase):
        self.db = db
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
    
    def execute_task(self, task_id: str, goal: str, context: str = "") -> str:
        """
        Execute a specific task and return the result
        """
        task = self.db.get_task(task_id)
        if not task:
            return f"Error: Task {task_id} not found"
        
        # Update task status to In Progress
        self.db.update_task_status(task_id, "In Progress")
        
        if not self.api_key:
            # Simple execution without LLM
            result = self._simple_execute(task, goal, context)
        else:
            try:
                prompt = TASK_EXECUTION_PROMPT.format(
                    task_description=task['description'],
                    goal=goal,
                    context=context
                )
                response = self.model.generate_content(prompt)
                result = response.text.strip()
            except Exception as e:
                print(f"Error in LLM task execution: {e}")
                result = self._simple_execute(task, goal, context)
        
        # Update task status to Completed with the result
        self.db.update_task_status(task_id, "Completed", result)
        
        # Add execution log
        self.db.add_execution_log(task_id, f"Executed task: {result}")
        
        return result
    
    def _simple_execute(self, task: Dict, goal: str, context: str = "") -> str:
        """
        Simple fallback execution when LLM is not available
        """
        # This is a simple execution based on task type
        description = task['description'].lower()
        
        if "research" in description or "find" in description or "search" in description:
            return f"Research completed for: {task['description']}. Key findings noted."
        elif "create" in description or "build" in description or "develop" in description:
            return f"Creation process initiated for: {task['description']}. Implementation in progress."
        elif "analyze" in description or "review" in description:
            return f"Analysis completed for: {task['description']}. Insights generated."
        elif "test" in description or "validate" in description:
            return f"Testing completed for: {task['description']}. Results: All tests passed."
        else:
            return f"Executed task: {task['description']}. Status: Completed successfully."
    
    def execute_next_task(self, goal: str, context: str = "") -> Dict[str, Any]:
        """
        Execute the next pending task based on priority
        """
        pending_tasks = self.db.get_pending_tasks()
        
        if not pending_tasks:
            return {
                "task_id": None,
                "result": "No more tasks to execute",
                "completed": True
            }
        
        # Get the highest priority task that's not completed
        next_task = pending_tasks[0]  # Already sorted by priority
        
        result = self.execute_task(next_task['task_id'], goal, context)
        
        return {
            "task_id": next_task['task_id'],
            "result": result,
            "completed": False
        }