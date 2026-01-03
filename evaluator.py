import json
import re
from typing import Dict, List
from prompts import TASK_EVALUATION_PROMPT, GOAL_ACHIEVEMENT_PROMPT
from database import TaskDatabase
import google.generativeai as genai
import os

class TaskEvaluator:
    def __init__(self, db: TaskDatabase):
        self.db = db
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-pro')
    
    def evaluate_task(self, task_id: str, goal: str, context: str = "") -> Dict:
        """
        Evaluate the execution of a specific task
        """
        task = self.db.get_task(task_id)
        if not task:
            return {
                "success": False,
                "feedback": f"Task {task_id} not found",
                "needs_revision": False
            }
        
        if not task['result']:
            return {
                "success": False,
                "feedback": f"Task {task_id} has no result to evaluate",
                "needs_revision": False
            }
        
        if not self.api_key:
            # Simple evaluation without LLM
            return self._simple_evaluate(task, goal, context)
        
        try:
            prompt = TASK_EVALUATION_PROMPT.format(
                task_description=task['description'],
                result=task['result'],
                goal=goal,
                context=context
            )
            response = self.model.generate_content(prompt)
            evaluation_text = response.text.strip()
            
            # Simple parsing of the evaluation
            success = "not" not in evaluation_text.lower() and "failed" not in evaluation_text.lower()
            needs_revision = "revise" in evaluation_text.lower() or "change" in evaluation_text.lower()
            
            return {
                "success": success,
                "feedback": evaluation_text,
                "needs_revision": needs_revision
            }
        except Exception as e:
            print(f"Error in LLM task evaluation: {e}")
            return self._simple_evaluate(task, goal, context)
    
    def _simple_evaluate(self, task: Dict, goal: str, context: str = "") -> Dict:
        """
        Simple fallback evaluation when LLM is not available
        """
        # Simple evaluation based on result content
        result = task['result'].lower()
        
        success_keywords = ['completed', 'success', 'done', 'achieved', 'passed']
        failure_keywords = ['failed', 'error', 'not', 'cannot', 'unable']
        
        success = any(keyword in result for keyword in success_keywords)
        failure = any(keyword in result for keyword in failure_keywords)
        
        if failure and not success:
            needs_revision = True
            feedback = f"Task did not complete successfully. Result: {task['result']}"
        elif success:
            needs_revision = False
            feedback = f"Task completed successfully. Result: {task['result']}"
        else:
            needs_revision = False
            feedback = f"Task evaluation: {task['result']}"
        
        return {
            "success": success and not failure,
            "feedback": feedback,
            "needs_revision": needs_revision
        }
    
    def check_goal_achievement(self, goal: str) -> Dict:
        """
        Check if the overall goal has been achieved
        """
        all_tasks = self.db.get_all_tasks()
        completed_tasks = [task for task in all_tasks if task['status'] == 'Completed']
        
        if not completed_tasks:
            return {
                "achieved": False,
                "progress": 0,
                "feedback": "No tasks have been completed yet."
            }
        
        if not self.api_key:
            # Simple goal achievement check without LLM
            return self._simple_goal_check(goal, completed_tasks)
        
        try:
            completed_tasks_text = "\n".join([
                f"- {task['description']}: {task['result'][:100]}..." if len(task['result']) > 100 else f"- {task['description']}: {task['result']}"
                for task in completed_tasks
            ])
            
            prompt = GOAL_ACHIEVEMENT_PROMPT.format(
                goal=goal,
                completed_tasks=completed_tasks_text
            )
            response = self.model.generate_content(prompt)
            evaluation_text = response.text.strip()
            
            achieved = "yes" in evaluation_text.lower() or "achieved" in evaluation_text.lower()
            progress = len(completed_tasks) / len(all_tasks) if all_tasks else 0
            
            return {
                "achieved": achieved,
                "progress": progress,
                "feedback": evaluation_text
            }
        except Exception as e:
            print(f"Error in LLM goal achievement check: {e}")
            return self._simple_goal_check(goal, completed_tasks)
    
    def _simple_goal_check(self, goal: str, completed_tasks: List[Dict]) -> Dict:
        """
        Simple fallback goal achievement check when LLM is not available
        """
        all_tasks = self.db.get_all_tasks()
        progress = len(completed_tasks) / len(all_tasks) if all_tasks else 0
        
        # Simple heuristic to determine if goal is achieved
        if progress >= 0.8:  # If 80% of tasks are completed
            achieved = True
            feedback = f"Goal likely achieved. {len(completed_tasks)}/{len(all_tasks)} tasks completed."
        else:
            achieved = False
            feedback = f"Goal not yet achieved. {len(completed_tasks)}/{len(all_tasks)} tasks completed."
        
        return {
            "achieved": achieved,
            "progress": progress,
            "feedback": feedback
        }
    
    def evaluate_all_tasks(self, goal: str, context: str = "") -> Dict:
        """
        Evaluate all completed tasks and determine overall progress
        """
        all_tasks = self.db.get_all_tasks()
        completed_tasks = [task for task in all_tasks if task['status'] == 'Completed']
        
        evaluations = []
        for task in completed_tasks:
            evaluation = self.evaluate_task(task['task_id'], goal, context)
            evaluations.append({
                "task_id": task['task_id'],
                "description": task['description'],
                "evaluation": evaluation
            })
        
        goal_check = self.check_goal_achievement(goal)
        
        return {
            "task_evaluations": evaluations,
            "goal_evaluation": goal_check,
            "total_tasks": len(all_tasks),
            "completed_tasks": len(completed_tasks)
        }