import streamlit as st
import time
import threading
from agent import TaskManagingAgent
from database import TaskDatabase

# Initialize session state
if 'agent' not in st.session_state:
    st.session_state.agent = None
if 'tasks' not in st.session_state:
    st.session_state.tasks = []
if 'logs' not in st.session_state:
    st.session_state.logs = []
if 'goal_submitted' not in st.session_state:
    st.session_state.goal_submitted = False
if 'agent_running' not in st.session_state:
    st.session_state.agent_running = False

# Streamlit app title
st.title("🤖 Task-Managing AI Agent")
st.markdown("""
This autonomous AI agent accepts a high-level goal, breaks it into smaller tasks,
prioritizes them, executes step-by-step, evaluates progress, and updates task status automatically.
""")

# Input for user goal
goal = st.text_input("Enter your high-level goal:", placeholder="e.g., Create a Python program that analyzes text data...")

# Start agent button
if st.button("🚀 Start Agent", disabled=st.session_state.agent_running or not goal.strip()):
    st.session_state.goal_submitted = True
    st.session_state.agent_running = True
    
    # Initialize the agent
    st.session_state.agent = TaskManagingAgent()
    
    # Plan tasks initially
    st.session_state.agent.planner.add_tasks_to_db(goal)
    st.session_state.tasks = st.session_state.agent.get_current_tasks()
    
    st.success(f"Agent started with goal: {goal}")

# Stop agent button
if st.button("🛑 Stop Agent", disabled=not st.session_state.agent_running):
    if st.session_state.agent:
        st.session_state.agent.stop_agent()
    st.session_state.agent_running = False
    st.info("Agent stopped by user")

# Display current tasks if agent is initialized
if st.session_state.agent:
    st.subheader("📋 Current Task List")
    
    # Refresh tasks
    st.session_state.tasks = st.session_state.agent.get_current_tasks()
    
    if st.session_state.tasks:
        # Create a dataframe for better display
        import pandas as pd
        df = pd.DataFrame(st.session_state.tasks)
        
        # Reorder columns for better display
        df = df[['task_id', 'description', 'priority', 'status', 'result']]
        df = df.rename(columns={
            'task_id': 'ID',
            'description': 'Description',
            'priority': 'Priority',
            'status': 'Status',
            'result': 'Result'
        })
        
        # Display the dataframe
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No tasks yet. Start the agent to generate tasks.")

# Display execution logs
if st.session_state.agent:
    st.subheader("📝 Execution Logs")
    
    # Get latest logs
    logs = st.session_state.agent.get_execution_logs()
    st.session_state.logs = logs
    
    if st.session_state.logs:
        for log in st.session_state.logs[:20]:  # Show last 20 logs
            st.text(f"[{log['timestamp']}] Task {log['task_id']}: {log['log_message'][:100]}...")
    else:
        st.info("No execution logs yet.")

# Agent status
if st.session_state.agent_running:
    st.subheader("Agent Status")
    st.progress(50)  # This is just visual, in a real app you'd calculate actual progress
    st.info("Agent is running...")

# Run the agent in a separate thread if started
if st.session_state.agent_running and st.session_state.agent:
    # Check if goal is achieved
    if st.session_state.agent.running:
        evaluation = st.session_state.agent.evaluator.check_goal_achievement(goal)
        if evaluation['achieved']:
            st.session_state.agent_running = False
            st.balloons()
            st.success(f"🎉 Goal achieved! Progress: {evaluation['progress']:.2%}")
            
            # Show final results
            final_results = st.session_state.agent.evaluator.evaluate_all_tasks(goal)
            st.subheader("Final Results")
            st.json(final_results)
    else:
        # Agent has finished naturally
        st.session_state.agent_running = False
        st.info("Agent has finished processing.")

# Add some styling
st.markdown("""
<style>
    .stDataFrame { 
        width: 100% !important;
    }
    .stAlert {
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)