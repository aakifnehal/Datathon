import requests
import json
import os
import threading
import http.server
import socketserver
from dotenv import load_dotenv
import time

load_dotenv()

# URL of the local API
API_URL = "http://localhost:8000/extract-bill-data"

# We will serve the downloaded samples locally
PORT = 8001
DIRECTORY = "d:/Datathon/data/samples/TRAINING_SAMPLES"

def serve_files():
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=DIRECTORY, **kwargs)
    
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"Serving files at port {PORT}")
        httpd.serve_forever()

def test_api():
    # Start file server in background
    # Note: This is a bit hacky for a script, but good for self-contained test
    # In a real scenario, we'd just assume the URL is valid.
    # But here I want to verify the extraction logic, so I need a valid URL.
    
    # Let's verify we have files
    files = os.listdir(DIRECTORY)
    if not files:
        print("No files found in sample directory")
        return

    sample_file = files[0]
    local_url = f"http://localhost:{PORT}/{sample_file}"
    
    print(f"Testing with {local_url}")
    
    payload = {
        "document": local_url
    }
    
    try:
        print(f"Sending request to {API_URL}...")
        response = requests.post(API_URL, json=payload)
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response JSON:")
            print(json.dumps(response.json(), indent=2))
        else:
            print("Error Response:")
            print(response.text)
            
    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == "__main__":
    # Start the server in a separate thread
    t = threading.Thread(target=serve_files, daemon=True)
    t.start()
    time.sleep(2) # Wait for server to start
    
    test_api()
