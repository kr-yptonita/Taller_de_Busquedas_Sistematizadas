import urllib.request
import urllib.parse
import json

query = '("uncanny valley" OR "uncanny valley effect") AND (audio OR "acoustic signals" OR "speech synthesis" OR "digital signal processing" OR "Speech Acoustics" OR "Signal Processing, Computer-Assisted")'

url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={urllib.parse.quote(query)}&retmode=json"

try:
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode())
        print(f"Results for full query: {data['esearchresult']['count']}")
except Exception as e:
    print(e)
