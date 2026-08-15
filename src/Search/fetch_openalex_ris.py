import urllib.request
import json
import urllib.parse
import os

# Base query: "uncanny valley" AND audio/speech concepts
query = '"uncanny valley" AND (audio OR "speech synthesis" OR voice OR acoustic OR psychoacoustics)'
url = f"https://api.openalex.org/works?search={urllib.parse.quote(query)}&per-page=200"

print(f"Fetching data from OpenAlex...")

try:
    req = urllib.request.Request(url, headers={'User-Agent': 'mailto:test@example.com'})
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        works = data.get('results', [])
        
    print(f"Found {data['meta']['count']} results, retrieving top {len(works)} for VOSviewer.")
    
    ris_content = ""
    for work in works:
        ris_content += "TY  - JOUR\n"
        if work.get('title'):
            ris_content += f"TI  - {work['title']}\n"
        
        for author in work.get('authorships', []):
            name = author.get('author', {}).get('display_name')
            if name:
                ris_content += f"AU  - {name}\n"
                
        if work.get('publication_year'):
            ris_content += f"PY  - {work['publication_year']}\n"
            
        if work.get('primary_location') and work['primary_location'].get('source'):
            journal = work['primary_location']['source'].get('display_name')
            if journal:
                ris_content += f"JO  - {journal}\n"
                
        if work.get('doi'):
            ris_content += f"DO  - {work['doi']}\n"
            
        if work.get('abstract_inverted_index'):
            # Reconstruct abstract
            inv_idx = work['abstract_inverted_index']
            word_index = []
            for word, positions in inv_idx.items():
                for pos in positions:
                    word_index.append((pos, word))
            word_index.sort()
            abstract = " ".join([w for p, w in word_index])
            ris_content += f"AB  - {abstract}\n"
            
        ris_content += "ER  - \n\n"
        
    with open("datos_vosviewer.ris", "w", encoding="utf-8") as f:
        f.write(ris_content)
        
    print("Successfully saved to datos_vosviewer.ris")

except Exception as e:
    print(f"Error: {e}")
