import requests
import sys

BASE_URL = "http://127.0.0.1:8000/api/v1"

def print_result(step, response):
    if response.status_code in [200, 201]:
        print(f"PASS: {step} - OK ({response.status_code})")
        return response.json()
    else:
        print(f"FAIL: {step} - FAILED ({response.status_code})")
        print(response.text)
        return None

def main():
    # 1. Verify Swagger
    resp = requests.get("http://127.0.0.1:8000/docs")
    if resp.status_code == 200:
        print("PASS: Swagger (/docs) - OK (200)")
    else:
        print("FAIL: Swagger (/docs) - FAILED")

    # 2. Register
    email = "test_user_verify@example.com"
    pw = "StrongPass123"
    payload = {"email": email, "password": pw, "first_name": "Test", "last_name": "User", "role": "candidate"}
    resp = requests.post(f"{BASE_URL}/auth/register", json=payload)
    if resp.status_code == 400 and "already registered" in resp.text:
        print("✅ Auth Register - ALREADY EXISTS (Skipping)")
    else:
        print_result("Auth Register", resp)

    # 3. Login
    resp = requests.post(f"{BASE_URL}/auth/login", data={"username": email, "password": pw})
    data = print_result("Auth Login", resp)
    if not data:
        sys.exit(1)
    
    token = data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 4. Resume Upload
    # Create a dummy PDF
    with open("dummy.pdf", "wb") as f:
        f.write(b"%PDF-1.4 dummy content")
    
    with open("dummy.pdf", "rb") as f:
        files = {"file": ("dummy.pdf", f, "application/pdf")}
        resp = requests.post(f"{BASE_URL}/resumes/upload", headers=headers, files=files)
    
    res_data = print_result("Resume Upload", resp)
    if not res_data:
        sys.exit(1)
    
    resume_id = res_data["id"]

    # 5. Resume Parse
    # Wait, the parsing requires actual text extraction, it might fail on a dummy PDF if the parsing service tries to run PyPDF2 and fails. Let's see if it just returns an error or crashes.
    resp = requests.post(f"{BASE_URL}/resumes/{resume_id}/parse", headers=headers)
    print_result("Resume Parsing", resp)

    # 6. Skill Extraction
    resp = requests.post(f"{BASE_URL}/resumes/{resume_id}/extract-skills", headers=headers)
    print_result("Skill Extraction", resp)

    # 7. Candidate Ranking
    # Assuming a job exists or we can just hit the endpoint with a dummy UUID
    import uuid
    dummy_job_id = str(uuid.uuid4())
    resp = requests.post(f"{BASE_URL}/ranking/jobs/{dummy_job_id}/rank", headers=headers)
    print_result("Candidate Ranking", resp)

if __name__ == "__main__":
    main()
