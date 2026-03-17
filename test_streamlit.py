"""Test if Streamlit app is running"""
import time
import requests

print("Waiting for Streamlit to start...")
for i in range(30):  # Try for 30 seconds
    try:
        response = requests.get("http://localhost:8501/", timeout=2)
        print(f"✓ Streamlit app is running on http://localhost:8501")
        print(f"  Status: {response.status_code}")
        break
    except requests.exceptions.ConnectionError:
        if i % 5 == 0:
            print(f"  Attempt {i//5 + 1}/6... (waiting for Streamlit to start)")
        time.sleep(1)
else:
    print("⚠ Streamlit did not start within 30 seconds")
