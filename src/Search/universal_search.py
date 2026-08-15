import os
import re
import json
import urllib.parse
import xml.etree.ElementTree as ET
try:
    import requests
except ImportError:
    print("Por favor, instala la librería 'requests' (pip install -r requirements.txt)")
    exit(1)

# Rutas
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
API_KEYS_FILE = os.path.join(BASE_DIR, 'api_keys.txt')
ALGORITMO_FILE = os.path.join(BASE_DIR, '..', '..', 'Reporte', 'secciones', '05_algoritmo.tex')
BVS_FILE = os.path.join(BASE_DIR, 'bvs.ris')
OUTPUT_FILE = os.path.join(BASE_DIR, 'resultados_totales.ris')

def load_api_keys():
    keys = {'SCOPUS': None, 'WOS': None, 'DIMENSIONS': None}
    if os.path.exists(API_KEYS_FILE):
        with open(API_KEYS_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('SCOPUS_API_KEY='):
                    val = line.split('=', 1)[1].strip()
                    if val: keys['SCOPUS'] = val
                elif line.startswith('WOS_API_KEY='):
                    val = line.split('=', 1)[1].strip()
                    if val: keys['WOS'] = val
                elif line.startswith('DIMENSIONS_API_KEY='):
                    val = line.split('=', 1)[1].strip()
                    if val: keys['DIMENSIONS'] = val
    return keys

def load_algorithm():
    if not os.path.exists(ALGORITMO_FILE):
        print(f"No se encontró el archivo de algoritmo en: {ALGORITMO_FILE}")
        return ""
    
    with open(ALGORITMO_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Extraer el bloque verbatim correspondiente al algoritmo en inglés
    matches = re.findall(r'\\textbf\{Inglés[^\}]*\}\s*:\\begin\{verbatim\}(.*?)\\end\{verbatim\}', content, re.DOTALL)
    if not matches:
        matches = re.findall(r'\\begin\{verbatim\}(.*?)\\end\{verbatim\}', content, re.DOTALL)
    if matches:
        query = matches[0].replace('\n', ' ').strip()
        query = re.sub(r'\s+', ' ', query)
        return query
    return ""

def format_ris_entry(title, authors, year, journal, doi, abstract, db_source):
    ris = "TY  - JOUR\n"
    if title: ris += f"TI  - {title}\n"
    for au in authors: ris += f"AU  - {au}\n"
    if year: ris += f"PY  - {year}\n"
    if journal: ris += f"JO  - {journal}\n"
    if doi: ris += f"DO  - {doi}\n"
    if abstract: ris += f"AB  - {abstract}\n"
    ris += f"DB  - {db_source}\n"
    ris += "ER  - \n\n"
    return ris

def fetch_openalex(query):
    print("Consultando OpenAlex...")
    # OpenAlex funciona mejor sin los paréntesis extremos si engloban todo, 
    # pero soporta booleanos completos de forma nativa.
    url = f"https://api.openalex.org/works?search={urllib.parse.quote(query)}&per-page=100"
    results_ris = ""
    count = 0
    try:
        response = requests.get(url, headers={'User-Agent': 'mailto:user@example.com'})
        if response.status_code == 200:
            data = response.json()
            works = data.get('results', [])
            count = len(works)
            for work in works:
                title = work.get('title', '')
                authors = [a.get('author', {}).get('display_name', '') for a in work.get('authorships', []) if a.get('author', {}).get('display_name')]
                year = work.get('publication_year', '')
                journal = work.get('primary_location', {}).get('source', {}).get('display_name', '') if work.get('primary_location') and work.get('primary_location').get('source') else ''
                doi = work.get('doi', '')
                
                abstract = ""
                inv_idx = work.get('abstract_inverted_index')
                if inv_idx:
                    word_index = []
                    for word, positions in inv_idx.items():
                        for pos in positions:
                            word_index.append((pos, word))
                    word_index.sort()
                    abstract = " ".join([w for p, w in word_index])
                
                results_ris += format_ris_entry(title, authors, year, journal, doi, abstract, "OpenAlex")
    except Exception as e:
        print(f"Error en OpenAlex: {e}")
    print(f" -> Recuperados {count} registros de OpenAlex.")
    return results_ris

def fetch_pubmed(query):
    print("Consultando PubMed...")
    results_ris = ""
    count = 0
    try:
        # 1. Buscar IDs
        search_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={urllib.parse.quote(query)}&retmode=json&retmax=100"
        search_res = requests.get(search_url)
        if search_res.status_code == 200:
            id_list = search_res.json().get('esearchresult', {}).get('idlist', [])
            count = len(id_list)
            if id_list:
                # 2. Obtener detalles en XML para reconstruir el RIS
                ids_str = ",".join(id_list)
                fetch_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id={ids_str}&retmode=xml"
                fetch_res = requests.get(fetch_url)
                
                root = ET.fromstring(fetch_res.content)
                for article in root.findall('.//PubmedArticle'):
                    title = ""
                    title_elem = article.find('.//ArticleTitle')
                    if title_elem is not None and title_elem.text: title = title_elem.text
                    
                    year = ""
                    year_elem = article.find('.//PubDate/Year')
                    if year_elem is not None and year_elem.text: year = year_elem.text
                    
                    journal = ""
                    journal_elem = article.find('.//Title')
                    if journal_elem is not None and journal_elem.text: journal = journal_elem.text
                    
                    doi = ""
                    for elId in article.findall('.//ArticleId'):
                        if elId.attrib.get('IdType') == 'doi':
                            doi = elId.text
                            break
                            
                    abstract = ""
                    abstract_elem = article.find('.//AbstractText')
                    if abstract_elem is not None and abstract_elem.text: abstract = abstract_elem.text
                    
                    authors = []
                    for author in article.findall('.//Author'):
                        lastname = author.find('LastName')
                        forename = author.find('ForeName')
                        if lastname is not None and lastname.text:
                            name = lastname.text
                            if forename is not None and forename.text: name += f", {forename.text}"
                            authors.append(name)
                            
                    results_ris += format_ris_entry(title, authors, year, journal, doi, abstract, "PubMed")
    except Exception as e:
        print(f"Error en PubMed: {e}")
    print(f" -> Recuperados {count} registros de PubMed.")
    return results_ris

def fetch_scopus(query, api_key):
    print("Consultando Scopus...")
    if not api_key:
        print(" -> Saltado: No se proporcionó API Key para Scopus.")
        return ""
    # Implementación básica para Scopus
    # Requiere encabezado X-ELS-APIKey
    # URL: https://api.elsevier.com/content/search/scopus?query={query}
    results_ris = ""
    try:
        url = f"https://api.elsevier.com/content/search/scopus?query={urllib.parse.quote(query)}"
        headers = {'X-ELS-APIKey': api_key, 'Accept': 'application/json'}
        res = requests.get(url, headers=headers)
        if res.status_code == 200:
            data = res.json()
            entries = data.get('search-results', {}).get('entry', [])
            print(f" -> Recuperados {len(entries)} registros de Scopus.")
            for entry in entries:
                title = entry.get('dc:title', '')
                journal = entry.get('prism:publicationName', '')
                doi = entry.get('prism:doi', '')
                year = entry.get('prism:coverDate', '')[:4] if entry.get('prism:coverDate') else ''
                authors = [entry.get('dc:creator', '')] if entry.get('dc:creator') else []
                # Scopus API de busqueda gratuita rara vez da el abstract completo, requiere efetch completo
                abstract = ""
                results_ris += format_ris_entry(title, authors, year, journal, doi, abstract, "Scopus")
        else:
            print(f" -> Error en Scopus API: Código {res.status_code}")
    except Exception as e:
        print(f" -> Error en Scopus: {e}")
    return results_ris

def fetch_wos(query, api_key):
    print("Consultando Web of Science (WoS)...")
    if not api_key:
        print(" -> Saltado: No se proporcionó API Key para WoS.")
        return ""
    # Esqueleto de consulta para Clarivate API
    print(" -> Implementación WoS pendiente de Endpoint específico.")
    return ""

def fetch_dimensions(query, api_key):
    print("Consultando Dimensions...")
    if not api_key:
        print(" -> Saltado: No se proporcionó API Key para Dimensions.")
        return ""
    # Esqueleto de consulta para Dimensions DSL API
    print(" -> Implementación Dimensions pendiente de DSL API.")
    return ""

def read_bvs_ris():
    print("Buscando exportación manual de BVS (bvs.ris)...")
    if os.path.exists(BVS_FILE):
        try:
            with open(BVS_FILE, 'r', encoding='utf-8') as f:
                content = f.read()
            print(" -> Integrado bvs.ris con éxito.")
            return content
        except Exception as e:
            print(f" -> Error al leer bvs.ris: {e}")
            return ""
    else:
        print(" -> Saltado: No se encontró bvs.ris en la carpeta src/Search.")
        return ""

def main():
    print("==================================================")
    print(" BÚSQUEDA BIBLIOMÉTRICA UNIVERSAL (RIS GENERATOR) ")
    print("==================================================")
    
    query = load_algorithm()
    if not query:
        print("Error: No se pudo obtener la cadena de búsqueda del archivo 05_algoritmo.tex.")
        return
        
    print(f"\n[+] Algoritmo cargado:\n{query[:100]}...\n")
    
    api_keys = load_api_keys()
    
    final_ris = ""
    
    # Fuentes Abiertas
    final_ris += fetch_openalex(query)
    final_ris += fetch_pubmed(query)
    
    # Fuentes Cerradas
    final_ris += fetch_scopus(query, api_keys['SCOPUS'])
    final_ris += fetch_wos(query, api_keys['WOS'])
    final_ris += fetch_dimensions(query, api_keys['DIMENSIONS'])
    
    # Fuentes Manuales
    final_ris += read_bvs_ris()
    
    if final_ris:
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            f.write(final_ris)
        print(f"\n[+] ÉXITO: Los resultados unificados se han guardado en: {OUTPUT_FILE}")
        print("Puedes importar este archivo directamente en VOSviewer.")
    else:
        print("\n[-] No se encontraron resultados o hubo un error en las consultas.")

if __name__ == "__main__":
    main()
