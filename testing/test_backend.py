import requests
import json

def test_backend():
    print("Testing backend connection...")
    
    # Test data
    test_data = {
        "links": [
            "https://www.google.com",
            "http://suspicious-phishing-site.com",
            "https://github.com"
        ]
    }
    
    try:
        # Make request to backend
        print("\nSending POST request to http://localhost:5000/predict")
        print("Request data:", json.dumps(test_data, indent=2))
        
        response = requests.post(
            'http://localhost:5000/predict',
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        
        print("\nResponse status:", response.status_code)
        print("Response headers:", dict(response.headers))
        print("Response body:", json.dumps(response.json(), indent=2))
        
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to backend. Is it running?")
        return False
    except Exception as e:
        print("\nERROR:", str(e))
        return False

if __name__ == "__main__":
    test_backend() 