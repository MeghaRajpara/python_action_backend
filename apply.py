import os
import json
import hmac
import hashlib
import requests
from datetime import datetime, timezone

def submit_application():

    URL = "https://b12.io/apply/submission"
    secret_str = os.getenv('SIGNING_SECRET')
    SECRET = secret_str.encode('utf-8')
    
    name = "Megha Rajpara"
    email = "rajpara.megha@gmail.com"
    resume_link = "https://www.linkedin.com/in/megha-rajpara/"
    
    # Environment variables provided by GitHub Actions
    repo_link = f"https://github.com/{os.getenv('GITHUB_REPOSITORY')}"
    run_id = os.getenv('GITHUB_RUN_ID')
    action_run_link = f"{repo_link}/actions/runs/{run_id}"

    # 1. Create the payload with an ISO 8601 timestamp
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z'),
        "name": name,
        "email": email,
        "resume_link": resume_link,
        "repository_link": repo_link,
        "action_run_link": action_run_link
    }

    # 2. Canonicalize JSON: No extra whitespace, sorted keys, UTF-8 encoded
    raw_json = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode('utf-8')

    # 3. Generate HMAC-SHA256 signature
    signature_hash = hmac.new(SECRET, raw_json, hashlib.sha256).hexdigest()
    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": f"sha256={signature_hash}"
    }

    # 4. POST the request
    response = requests.post(URL, data=raw_json, headers=headers)

    # 5. Handle response
    if response.status_code == 200:
        data = response.json()
        if data.get("success"):
            print(f"Submission Successful!")
            print(f"Receipt: {data.get('receipt')}")
        else:
            print(f"Server returned success=false: {response.text}")
    else:
        print(f"Submission failed with status {response.status_code}")
        print(response.text)
        exit(1)

if __name__ == "__main__":
    submit_application()