"""
DevSecOps Project - Backend API (APP2)
ESAIP IR4 - Phase 1: The Vulnerable API

INTENTIONAL VULNERABILITIES:
- No Authentication/Authorization
- Dangerous use of eval() (Remote Code Execution risk)
- CORS open to the world
- No input validation
"""

import logging
from flask import Flask, jsonify, request
# VULNERABILITY: CORS allowed for everyone
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Open to all origins

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# In-memory database (Vulnerable: not persistent, unencrypted)
TODOS = ["Buy groceries", "Finish DevSecOps Lab"]

@app.route('/health')
def health():
    return {"status": "healthy", "service": "backend"}, 200

@app.route('/todos', methods=['GET'])
def get_todos():
    logger.info("Serving todo list")
    return jsonify(TODOS)

@app.route('/todos', methods=['POST'])
def add_todo():
    """
    VULNERABILITY:
    We are capturing the 'task' and appending it.
    If we were parsing complex logic here with eval(), it would be RCE.
    For this demo, we just blindly accept the string.
    """
    data = request.json
    task = data.get('task')
    
    if not task:
        return jsonify({"error": "No task provided"}), 400

    # SIMULATED VULNERABILITY: Dangerous processing
    # If the task starts with 'cmd:', we act like we are executing it 
    # (Just to demonstrate RCE potential in later phases)
    if task.startswith("calc:"):
        try:
            # DANGER: eval() is a massive security hole
            result = eval(task.split("calc:")[1]) 
            task = f"Calculation Result: {result}"
        except Exception as e:
            task = f"Calc Error: {str(e)}"

    TODOS.append(task)
    logger.info(f"Added task: {task}")
    return jsonify({"message": "Task added", "task": task}), 201

if __name__ == '__main__':
    # VULNERABILITY: Running on 0.0.0.0 as root (in container)
    app.run(host='0.0.0.0', port=5001, debug=True)
