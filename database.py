import sqlite3
from typing import List, Dict, Optional
import json
from datetime import datetime

class TaskDatabase:
    def __init__(self, db_path: str = "task_agent.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize the database with tasks table"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tasks table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT UNIQUE NOT NULL,
                description TEXT NOT NULL,
                priority TEXT DEFAULT 'Medium',
                status TEXT DEFAULT 'Pending',
                result TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create execution logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS execution_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT,
                log_message TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks (task_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_task(self, task_id: str, description: str, priority: str = "Medium"):
        """Add a new task to the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO tasks (task_id, description, priority, status)
                VALUES (?, ?, ?, ?)
            ''', (task_id, description, priority, "Pending"))
            
            conn.commit()
        except sqlite3.IntegrityError:
            # Task already exists, update instead
            cursor.execute('''
                UPDATE tasks 
                SET description = ?, priority = ?, status = 'Pending', result = NULL
                WHERE task_id = ?
            ''', (description, priority, task_id))
            conn.commit()
        
        conn.close()
    
    def get_task(self, task_id: str) -> Optional[Dict]:
        """Get a specific task by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT task_id, description, priority, status, result, created_at, updated_at
            FROM tasks WHERE task_id = ?
        ''', (task_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'task_id': row[0],
                'description': row[1],
                'priority': row[2],
                'status': row[3],
                'result': row[4],
                'created_at': row[5],
                'updated_at': row[6]
            }
        return None
    
    def get_all_tasks(self) -> List[Dict]:
        """Get all tasks from the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT task_id, description, priority, status, result, created_at, updated_at
            FROM tasks ORDER BY 
                CASE priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                END,
                created_at
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        tasks = []
        for row in rows:
            tasks.append({
                'task_id': row[0],
                'description': row[1],
                'priority': row[2],
                'status': row[3],
                'result': row[4],
                'created_at': row[5],
                'updated_at': row[6]
            })
        
        return tasks
    
    def update_task_status(self, task_id: str, status: str, result: str = None):
        """Update task status and optionally result"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if result is not None:
            cursor.execute('''
                UPDATE tasks 
                SET status = ?, result = ?, updated_at = CURRENT_TIMESTAMP
                WHERE task_id = ?
            ''', (status, result, task_id))
        else:
            cursor.execute('''
                UPDATE tasks 
                SET status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE task_id = ?
            ''', (status, task_id))
        
        conn.commit()
        conn.close()
    
    def add_execution_log(self, task_id: str, log_message: str):
        """Add an execution log entry"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO execution_logs (task_id, log_message)
            VALUES (?, ?)
        ''', (task_id, log_message))
        
        conn.commit()
        conn.close()
    
    def get_execution_logs(self, task_id: str = None) -> List[Dict]:
        """Get execution logs, optionally filtered by task_id"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if task_id:
            cursor.execute('''
                SELECT task_id, log_message, timestamp
                FROM execution_logs
                WHERE task_id = ?
                ORDER BY timestamp DESC
            ''', (task_id,))
        else:
            cursor.execute('''
                SELECT task_id, log_message, timestamp
                FROM execution_logs
                ORDER BY timestamp DESC
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        logs = []
        for row in rows:
            logs.append({
                'task_id': row[0],
                'log_message': row[1],
                'timestamp': row[2]
            })
        
        return logs
    
    def get_pending_tasks(self) -> List[Dict]:
        """Get all pending tasks"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT task_id, description, priority, status, result, created_at, updated_at
            FROM tasks 
            WHERE status IN ('Pending', 'In Progress')
            ORDER BY 
                CASE priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                END,
                created_at
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        tasks = []
        for row in rows:
            tasks.append({
                'task_id': row[0],
                'description': row[1],
                'priority': row[2],
                'status': row[3],
                'result': row[4],
                'created_at': row[5],
                'updated_at': row[6]
            })
        
        return tasks