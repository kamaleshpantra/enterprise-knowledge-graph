import json
import random
import uuid
import os
from datetime import datetime, timedelta

# Definitions
EMPLOYEES = [
    {"id": "U01", "name": "Alice Smith", "role": "Backend Engineer"},
    {"id": "U02", "name": "Bob Jones", "role": "DevOps Engineer"},
    {"id": "U03", "name": "Charlie Brown", "role": "Frontend Engineer"},
    {"id": "U04", "name": "Diana Prince", "role": "Product Manager"},
    {"id": "U05", "name": "Eve Adams", "role": "Data Scientist"}
]

PROJECTS = ["Project Apollo", "Project Zeus", "Data Lake Migration"]
SERVICES = ["auth-service", "payment-gateway", "user-dashboard", "recommendation-engine"]
INCIDENTS = ["INC-402", "INC-501", "INC-699"]
TICKETS = ["ENG-1023", "ENG-1044", "DATA-201"]
REPOS = ["backend-monorepo", "frontend-app", "data-pipelines"]

# Templates to generate rich organizational interactions
THREAD_SCENARIOS = [
    # Scenario 1: Deployment & Incident
    [
        {"user": "U02", "text": "I am deploying the new {service} version to production now. Related to ticket {ticket}."},
        {"user": "U01", "text": "Wait, did PR #405 get merged into {repo} for {project}?"},
        {"user": "U02", "text": "Yes, <@U01> approved it this morning."},
        {"user": "U03", "text": "Uh oh, I'm seeing 500 errors on the frontend dashboard right after this deploy. Opening {incident}."},
        {"user": "U02", "text": "Rolling back {service}. Looks like it depends on the old database schema."}
    ],
    # Scenario 2: Architecture Decision
    [
        {"user": "U04", "text": "Team, for {project}, are we going with MongoDB or PostgreSQL for the new {service}?"},
        {"user": "U01", "text": "I strongly suggest PostgreSQL. We need ACID compliance for billing."},
        {"user": "U02", "text": "Agreed. I'll setup the AWS RDS instance today for {service}."},
        {"user": "U04", "text": "Perfect, capturing this architecture decision in {ticket}."}
    ],
    # Scenario 3: Bug triage
    [
        {"user": "U03", "text": "Hey <@U01>, users are reporting that the {service} is timing out."},
        {"user": "U01", "text": "Let me check the logs in Datadog... Ah, the database index is missing. I'll create a hotfix PR in {repo}."},
        {"user": "U02", "text": "Once you merge, let me know and I'll trigger the Jenkins pipeline for {project}."}
    ],
    # Scenario 4: AI/Data Pipeline
    [
        {"user": "U05", "text": "I just trained the new model for {project}. It's pushed to the MLflow registry."},
        {"user": "U01", "text": "Awesome. We can integrate that into {service} now."},
        {"user": "U02", "text": "Make sure {repo} has the updated dependencies before we deploy."}
    ]
]

def generate_data(num_threads=20):
    messages = []
    base_time = datetime.now() - timedelta(days=60)
    
    for i in range(num_threads):
        scenario = random.choice(THREAD_SCENARIOS)
        # Randomize time intervals between threads
        thread_ts_dt = base_time + timedelta(days=i*2, hours=random.randint(1, 12))
        thread_ts = str(thread_ts_dt.timestamp())
        
        # Select entities for this thread
        project = random.choice(PROJECTS)
        service = random.choice(SERVICES)
        incident = random.choice(INCIDENTS)
        ticket = random.choice(TICKETS)
        repo = random.choice(REPOS)
        
        for j, msg_template in enumerate(scenario):
            ts = str((thread_ts_dt + timedelta(minutes=j*random.randint(2, 15))).timestamp())
            text = msg_template["text"].format(
                project=project, service=service, incident=incident, 
                ticket=ticket, repo=repo
            )
            
            msg = {
                "client_msg_id": str(uuid.uuid4()),
                "type": "message",
                "text": text,
                "user": msg_template["user"],
                "ts": ts,
            }
            if j == 0:
                msg["thread_ts"] = ts
                thread_ts = ts
            else:
                msg["thread_ts"] = thread_ts
                
            messages.append(msg)
            
    # Also save users for context mapping later
    return messages, EMPLOYEES

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(script_dir), "data")
    os.makedirs(data_dir, exist_ok=True)
    
    messages, users = generate_data(30) # Generate 30 threads for a good graph
    
    with open(os.path.join(data_dir, "slack_export.json"), "w") as f:
        json.dump(messages, f, indent=4)
        
    with open(os.path.join(data_dir, "users.json"), "w") as f:
        json.dump(users, f, indent=4)
        
    print(f"Generated {len(messages)} synthetic Slack messages across 30 threads.")
    print(f"Data saved to {data_dir}")
