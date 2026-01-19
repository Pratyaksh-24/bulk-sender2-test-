import time
import requests
import os
import sys

# Configuration
API_URL = os.getenv('API_URL', 'http://localhost:8000')
# Internal Polling Endpoint
POLL_URL = f"{API_URL}/api/internal/poll"

def run_simulation_loop():
    print(f"🚀 Simulation Worker Starting... (Connecting to {API_URL})")
    print("This worker processes 'QUEUED' jobs by simulating message delivery.")
    
    while True:
        try:
            # 1. Check for work
            # For a real SaaS, use a token for the worker here too
            res = requests.get(POLL_URL)
            
            if res.status_code == 200:
                job = res.json()
                if job:
                    process_job(job)
                else:
                    sys.stdout.write(".")
                    sys.stdout.flush()
                    time.sleep(2)
            else:
                print(f"Server returned {res.status_code}")
                time.sleep(5)
                
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to API. Is backend.app running?")
            time.sleep(5)
        except Exception as e:
            print(f"❌ Error: {e}")
            time.sleep(5)

def process_job(job):
    job_id = job['id']
    total = job['progress']['total']
    
    print(f"\n[Worker] Picked up Job {job_id} ({total} items)")
    
    # Start
    update_progress(job_id, "running")
    
    # Simulate
    for i in range(total):
        # 1. Network Delay Simulation
        time.sleep(0.2) 
        
        # 2. Logic (Success/Fail chance)
        import random
        success = 1 if random.random() > 0.05 else 0
        failure = 1 - success
        
        # 3. Report
        update_progress(job_id, "running", success, failure)
        
        # ASCII Progress Bar
        percent = int(((i+1)/total)*20)
        bar = "█" * percent + "-" * (20-percent)
        sys.stdout.write(f"\rProgress: [{bar}] {i+1}/{total}")
        sys.stdout.flush()

    # Complete
    update_progress(job_id, "completed")
    print(f"\n✅ Job {job_id} Completed.\n")

def update_progress(job_id, status, success=0, failure=0):
    url = f"{API_URL}/api/internal/jobs/{job_id}/progress"
    requests.post(url, json={
        "status": status,
        "success_delta": success,
        "failure_delta": failure
    })

if __name__ == "__main__":
    run_simulation_loop()
