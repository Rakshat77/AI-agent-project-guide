import json
import re
from typing import List, Dict
from prompts import TASK_PLANNING_PROMPT
from database import TaskDatabase
import google.generativeai as genai
import os

class TaskPlanner:
    def __init__(self, db: TaskDatabase):
        self.db = db
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
    
    def plan_tasks(self, goal: str) -> List[Dict]:
        """
        Plan tasks for achieving the given goal using the LLM
        """
        if not self.api_key:
            # Fallback to simple task planning if no API key
            return self._simple_plan_tasks(goal)
        
        try:
            prompt = TASK_PLANNING_PROMPT.format(goal=goal)
            response = self.model.generate_content(prompt)
            
            # Extract JSON from the response
            text = response.text.strip()
            
            # Try to find JSON in the response
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                data = json.loads(json_str)
                
                # Validate and return tasks
                if 'tasks' in data and isinstance(data['tasks'], list):
                    tasks = []
                    for task_data in data['tasks']:
                        if all(key in task_data for key in ['id', 'description', 'priority']):
                            tasks.append({
                                'id': task_data['id'],
                                'description': task_data['description'],
                                'priority': task_data['priority']
                            })
                    return tasks
                else:
                    # If the response doesn't match expected format, use simple planning
                    return self._simple_plan_tasks(goal)
            else:
                # If no JSON found, use simple planning
                return self._simple_plan_tasks(goal)
                
        except Exception as e:
            print(f"Error in LLM task planning: {e}")
            return self._simple_plan_tasks(goal)
    
    def _simple_plan_tasks(self, goal: str) -> List[Dict]:
        """
        Simple fallback task planning when LLM is not available
        """
        # This is a simple heuristic-based task planner
        # In a real implementation, you'd want more sophisticated logic
        tasks = []
        
        # Basic task breakdown based on common patterns
        if "create" in goal.lower() or "build" in goal.lower() or "develop" in goal.lower():
            tasks.extend([
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Research requirements for {goal}",
                    "priority": "High"
                },
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Design implementation approach for {goal}",
                    "priority": "High"
                },
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Implement core functionality for {goal}",
                    "priority": "High"
                },
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Test and validate the implementation",
                    "priority": "Medium"
                }
            ])
        elif "analyze" in goal.lower() or "research" in goal.lower():
            tasks.extend([
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Gather relevant information for {goal}",
                    "priority": "High"
                },
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Analyze the gathered information",
                    "priority": "High"
                },
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Synthesize findings from the analysis",
                    "priority": "Medium"
                },
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Create summary report of the analysis",
                    "priority": "Low"
                }
            ])
        else:
            # Generic task breakdown
            tasks.extend([
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Understand the requirements for {goal}",
                    "priority": "High"
                },
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Plan the approach to achieve {goal}",
                    "priority": "High"
                },
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Execute the plan for {goal}",
                    "priority": "High"
                },
                {
                    "id": f"task_{len(tasks)+1}",
                    "description": f"Evaluate the results of achieving {goal}",
                    "priority": "Medium"
                }
            ])
        
        # Limit to 5 tasks to avoid overwhelming the agent
        return tasks[:5]
    
    def add_tasks_to_db(self, goal: str):
        """
        Plan tasks for the goal and add them to the database
        """
        tasks = self.plan_tasks(goal)
        
        for task in tasks:
            self.db.add_task(
                task_id=task['id'],
                description=task['description'],
                priority=task['priority']
            )
        
        return tasks