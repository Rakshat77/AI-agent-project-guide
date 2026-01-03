import time
from typing import Dict, List
from database import TaskDatabase
from planner import TaskPlanner
from executor import TaskExecutor
from evaluator import TaskEvaluator
import os

class TaskManagingAgent:
    def __init__(self, db_path: str = "task_agent.db"):
        self.db = TaskDatabase(db_path)
        self.planner = TaskPlanner(self.db)
        self.executor = TaskExecutor(self.db)
        self.evaluator = TaskEvaluator(self.db)
        self.running = False
    
    def start_agent(self, goal: str) -> Dict:
        """
        Start the agent with a specific goal
        Follows the PLAN → EXECUTE → EVALUATE → UPDATE TASK LIST → CONTINUE loop
        """
        self.running = True
        
        # Initial planning
        print(f"Planning tasks for goal: {goal}")
        self.planner.add_tasks_to_db(goal)
        
        iteration = 0
        max_iterations = 50  # Prevent infinite loops
        
        while self.running and iteration < max_iterations:
            print(f"\n--- Agent Iteration {iteration + 1} ---")
            
            # Check if goal is achieved
            evaluation = self.evaluator.check_goal_achievement(goal)
            if evaluation['achieved']:
                print(f"Goal achieved! Progress: {evaluation['progress']:.2%}")
                break
            
            # Execute next task
            execution_result = self.executor.execute_next_task(goal)
            if execution_result['completed']:
                print("No more tasks to execute.")
                break
            
            # Evaluate the executed task
            task_id = execution_result['task_id']
            task_evaluation = self.evaluator.evaluate_task(task_id, goal)
            
            print(f"Task {task_id} evaluation: Success={task_evaluation['success']}")
            
            # If task needs revision, update it
            if task_evaluation['needs_revision']:
                print(f"Task {task_id} needs revision. Implementing revision logic...")
                # In a full implementation, you would add logic to revise the task here
                # For now, we'll just log it
            
            # Add delay to make output readable
            time.sleep(1)
            iteration += 1
        
        # Final evaluation
        final_evaluation = self.evaluator.evaluate_all_tasks(goal)
        
        # Stop the agent
        self.running = False
        
        return {
            "goal": goal,
            "final_evaluation": final_evaluation,
            "iterations": iteration,
            "completed": evaluation['achieved']
        }
    
    def get_current_tasks(self) -> List[Dict]:
        """Get the current state of all tasks"""
        return self.db.get_all_tasks()
    
    def get_execution_logs(self, task_id: str = None) -> List[Dict]:
        """Get execution logs, optionally filtered by task_id"""
        return self.db.get_execution_logs(task_id)
    
    def stop_agent(self):
        """Stop the agent execution"""
        self.running = False

# Example usage
if __name__ == "__main__":
    agent = TaskManagingAgent()
    
    # Example goal
    goal = "Create a Python program that analyzes text data"
    
    print(f"Starting agent with goal: {goal}")
    result = agent.start_agent(goal)
    
    print(f"\nFinal result: {result}")