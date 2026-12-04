import urllib.request
import urllib.error
import json
import time

def test_api():
    print("Testing API...")
    # 1. Generate instance
    print("Generating 4x4 instance...")
    
    req1 = urllib.request.Request("http://127.0.0.1:8000/instance/generate", method="POST")
    req1.add_header('Content-Type', 'application/json')
    data1 = json.dumps({"n_sources": 4, "n_ngos": 4, "seed": 42}).encode('utf-8')
    
    with urllib.request.urlopen(req1, data=data1) as res:
        data = json.loads(res.read().decode('utf-8'))
        
    instance_id = data["instance_id"]
    print(f"Generated instance_id: {instance_id}")

    # 2. Call compare
    print("Calling /solve/compare...")
    t0 = time.time()
    
    req2 = urllib.request.Request("http://127.0.0.1:8000/solve/compare", method="POST")
    req2.add_header('Content-Type', 'application/json')
    data2 = json.dumps({"instance_id": instance_id}).encode('utf-8')
    
    with urllib.request.urlopen(req2, data=data2) as res:
        comp_data = json.loads(res.read().decode('utf-8'))
        
    t1 = time.time()
    
    print(f"Compare finished in {t1-t0:.2f}s")
    
    print(json.dumps(comp_data["comparison"], indent=2))
    
    # 3. Call compare.py locally on a generated json to check
    with open("data/test_instance_4x4.json", "w") as f:
        json.dump(data, f)
    
    print("Test finished successfully!")

if __name__ == "__main__":
    test_api()

