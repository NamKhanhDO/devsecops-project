"""
DevSecOps Project - Frontend Application (APP1)
ESAIP IR4 - Phase 1: Building and Understanding the Attack Surface

This Flask application serves as the user-facing interface for the ToDo application.
It communicates with the Backend API (APP2) to manage tasks.

INTENTIONAL VULNERABILITIES (for educational purposes - Phase 1):
- No input sanitization
- Verbose error messages exposed to users
- No CSRF protection
- Running as root (in container)
"""

import os
import logging
from flask import Flask, render_template_string, request, redirect, url_for

# External dependency for API communication
import requests

app = Flask(__name__)

# Configure logging (verbose for Phase 2 observability)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration via environment variables
# Default works for local development; K8s deployment will override
BACKEND_URL = os.environ.get('BACKEND_URL', 'http://127.0.0.1:5001')

# HTML Template (inline for simplicity)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DevSecOps ToDo App</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        h1 {
            color: #333;
            border-bottom: 2px solid #007bff;
            padding-bottom: 10px;
        }
        .info-box {
            background-color: #e7f3ff;
            border: 1px solid #b3d9ff;
            padding: 10px;
            border-radius: 5px;
            margin-bottom: 20px;
            font-size: 0.9em;
        }
        form {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        input[type="text"] {
            flex: 1;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
        }
        button {
            padding: 10px 20px;
            background-color: #007bff;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover {
            background-color: #0056b3;
        }
        ul {
            list-style-type: none;
            padding: 0;
        }
        li {
            background-color: white;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .error {
            background-color: #ffebee;
            color: #c62828;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
        .success {
            background-color: #e8f5e9;
            color: #2e7d32;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <h1>🔐 DevSecOps ToDo App</h1>
    
    <div class="info-box">
        <strong>Backend URL:</strong> {{ backend_url }}<br>
        <strong>Phase:</strong> 1 - DEV (No security hardening)
    </div>
    
    {% if error %}
    <div class="error">
        <strong>Error:</strong> {{ error }}
    </div>
    {% endif %}
    
    {% if success %}
    <div class="success">
        {{ success }}
    </div>
    {% endif %}
    
    <form action="/add" method="POST">
        <input type="text" name="task" placeholder="Enter a new task..." required>
        <button type="submit">Add Task</button>
    </form>
    
    <h2>📋 Tasks ({{ todos|length }})</h2>
    <ul>
        {% for todo in todos %}
            <li>{{ todo | safe  }}</li>
        {% else %}
            <li style="color: #999; font-style: italic;">No tasks yet. Add one above!</li>
        {% endfor %}
    </ul>
    
    <footer style="margin-top: 40px; color: #666; font-size: 0.8em;">
        ESAIP DevSecOps Project - Phase 1
    </footer>
</body>
</html>
"""


@app.route('/')
def index():
    """
    Main page - displays all todos and the add form.
    Fetches data from the Backend API (APP2).
    """
    logger.info(f"Received request for index page")
    
    error = request.args.get('error')
    success = request.args.get('success')
    todos = []
    
    try:
        # Call Backend API to get todos
        # VULNERABILITY: No timeout could lead to hanging (added timeout for stability)
        logger.info(f"Fetching todos from backend: {BACKEND_URL}/todos")
        response = requests.get(f"{BACKEND_URL}/todos", timeout=5)
        response.raise_for_status()
        todos = response.json()
        logger.info(f"Successfully fetched {len(todos)} todos")
        
    except requests.exceptions.ConnectionError as e:
        # VULNERABILITY: Exposing internal error details to user
        error = f"Cannot connect to backend service at {BACKEND_URL}. Error: {str(e)}"
        logger.error(f"Connection error: {e}")
        
    except requests.exceptions.Timeout as e:
        error = f"Backend service timeout. Error: {str(e)}"
        logger.error(f"Timeout error: {e}")
        
    except requests.exceptions.RequestException as e:
        error = f"Backend request failed. Error: {str(e)}"
        logger.error(f"Request error: {e}")
        
    except Exception as e:
        # VULNERABILITY: Catching all exceptions and exposing details
        error = f"Unexpected error: {str(e)}"
        logger.error(f"Unexpected error: {e}")
    
    return render_template_string(
        HTML_TEMPLATE,
        todos=todos,
        backend_url=BACKEND_URL,
        error=error,
        success=success
    )


@app.route('/add', methods=['POST'])
def add():
    """
    Add a new todo item via the Backend API.
    
    VULNERABILITIES:
    - No input validation/sanitization
    - No CSRF protection
    - Verbose error messages
    """
    task = request.form.get('task', '')
    
    # VULNERABILITY: No input validation - empty strings, XSS payloads, etc. pass through
    logger.info(f"Received request to add task: {task}")
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/todos",
            json={"task": task},
            timeout=5
        )
        response.raise_for_status()
        logger.info(f"Successfully added task: {task}")
        return redirect(url_for('index', success=f"Task '{task}' added successfully!"))
        
    except requests.exceptions.RequestException as e:
        # VULNERABILITY: Exposing error details
        logger.error(f"Failed to add task: {e}")
        return redirect(url_for('index', error=f"Failed to add task: {str(e)}"))
        
    except Exception as e:
        logger.error(f"Unexpected error adding task: {e}")
        return redirect(url_for('index', error=f"Unexpected error: {str(e)}"))


@app.route('/health')
def health():
    """
    Health check endpoint for Kubernetes probes.
    """
    return {"status": "healthy", "service": "frontend"}, 200


if __name__ == '__main__':
    logger.info(f"Starting Frontend Application...")
    logger.info(f"Backend URL configured as: {BACKEND_URL}")
    
    # VULNERABILITY: Debug mode and binding to all interfaces
    # In production, debug should be False and host should be restricted
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False  # Set to False for container deployment
    )
