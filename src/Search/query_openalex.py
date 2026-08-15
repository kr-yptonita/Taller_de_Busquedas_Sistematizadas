import urllib.request
import json

url = "https://api.openalex.org/works?search=uncanny%20valley%20audio"

try:
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode())
        print(f"Results for 'uncanny valley audio': {data['meta']['count']}")
except Exception as e:
    print(e)
