import requests
import time
import json

# Test the Flask application
base_url = "http://127.0.0.1:5000"

def test_login():
    """Test login functionality"""
    print("Testing login functionality...")
    
    # Test GET request to login page
    response = requests.get(f"{base_url}/login")
    if response.status_code == 200:
        print("✓ Login page loads successfully")
    else:
        print(f"✗ Login page failed: {response.status_code}")
        return False
    
    # Test login with admin credentials
    session = requests.Session()
    login_data = {
        'username': 'admin',
        'password': 'admin123',
        'csrf_token': ''  # We'll need to handle CSRF if enabled
    }
    
    # First get the login page to extract CSRF token if needed
    login_page = session.get(f"{base_url}/login")
    
    # Try to login
    login_response = session.post(f"{base_url}/login", data=login_data, allow_redirects=False)
    
    if login_response.status_code in [200, 302]:
        print("✓ Admin login successful")
        return session
    else:
        print(f"✗ Admin login failed: {login_response.status_code}")
        return False

def test_routes(session):
    """Test various routes"""
    print("\nTesting application routes...")
    
    routes_to_test = [
        "/",
        "/admin/questions",
        "/admin/users", 
        "/admin/stats",
        "/admin/governorates",
        "/reports/analytics"
    ]
    
    for route in routes_to_test:
        try:
            response = session.get(f"{base_url}{route}")
            if response.status_code == 200:
                print(f"✓ {route} - OK")
            else:
                print(f"✗ {route} - Failed ({response.status_code})")
        except Exception as e:
            print(f"✗ {route} - Error: {e}")

def main():
    print("Starting Flask application tests...")
    print("Make sure the Flask app is running on http://127.0.0.1:5000")
    
    # Wait a bit for the server to be ready
    time.sleep(2)
    
    # Test basic connectivity
    try:
        response = requests.get(base_url, timeout=5)
        print(f"✓ Server is responding (Status: {response.status_code})")
    except Exception as e:
        print(f"✗ Cannot connect to server: {e}")
        return
    
    # Test login
    session = test_login()
    if session:
        test_routes(session)
    
    print("\nTest completed!")

if __name__ == "__main__":
    main()