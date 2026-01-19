import time
import requests
import random

BACKEND_URL = "http://localhost:8000/api"

def run_worker(worker_id):
    print(f"Worker {worker_id} started...")
    
    while True:
        try:
            # 1. POLL
            response = requests.get(f"{BACKEND_URL}/internal/poll")
            job = response.json()
            
            if not job:
                # No work, sleep
                time.sleep(2)
                continue
                
            job_id = job['id']
            print(f"[{worker_id}] Picked up Job {job_id}")
            
            # 2. START
            requests.post(f"{BACKEND_URL}/internal/jobs/{job_id}/progress", json={"status": "running"})
            
            total = job['progress']['total']
            
            # 3. EXECUTE (Simulated)
            for i in range(total):
                time.sleep(0.5) # Simulate work (opening whatsapp, typing)
                
                # Report Progress every item (or batch)
                success = 1 if random.random() > 0.1 else 0
                failure = 1 - success
                
                requests.post(f"{BACKEND_URL}/internal/jobs/{job_id}/progress", json={
                    "status": "running",
                    "success_delta": success,
                    "failure_delta": failure
                })
                print(f"[{worker_id}] Job {job_id}: Processed {i+1}/{total}")
            
            # 4. COMPLETE
            requests.post(f"{BACKEND_URL}/internal/jobs/{job_id}/progress", json={"status": "completed"})
            print(f"[{worker_id}] Job {job_id} Finished.")
            
        except Exception as e:
            print(f"Worker Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    run_worker("simulated_worker_1")
