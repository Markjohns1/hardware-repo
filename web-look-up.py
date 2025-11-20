import requests

url = "https://www.tone-cafe.com/"

# Fetch headers and HTML
resp = requests.get(url)
html = resp.text
headers = resp.headers

print("HTTP Headers:\n", headers)

# Basic checks
if "wordpress" in html.lower():
    print("Likely WordPress")
if "wp-content" in html.lower():
    print("WordPress assets detected")
if "react" in html.lower():
    print("React might be used")

# Look at server info
server = headers.get("Server", "")
if server:
    print("Server info:", server)
