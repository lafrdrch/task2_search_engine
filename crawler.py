import requests
from bs4 import BeautifulSoup
from urllib.parse import urldefrag, urljoin, urlparse
import re

# where to start crawling
root = "https://www.goodreads.com"
server = urlparse(root).netloc

agenda = [root] # what to crawl next
visited = set() # what has already been crawled
'''
index: dict[str,list[str]]={}
def search(words):
    if not words:
        print("not words")
        return []
    query= " ".join(words).lower()
    query_words = re.findall(r"[a-zäöüß0-9]+", query)
    first_links= index.get(query_words[0],[])
    links_set= set(first_links)
    print(f"list vor for {list(links_set)}")
    for w in query_words[1:]:
        links_set &= set(index.get(w,[]))
        if not links_set:
            print("not return")
            return []
    return list(links_set)
'''
def crawler (root, crawllimit):
    server = urlparse(root).netloc
    unwanted= ["/about","/jobs","/adprefs","/ccbaprefs","/help","/user","/advertisers","/review","/ap/signin","/ap/register"]
    agenda = [root] # what to crawl next
    visited = set() # what has already been crawled
    documents= []
    while agenda and len(visited) <=crawllimit:
        url = agenda.pop(0)
        visited.add(url)

        # Get the page
        try:
            r = requests.get(
                url,
                headers={"User-Agent": "AIWebPageCheck/1.0"},
                timeout=15,
            )
        except requests.exceptions.Timeout:
            print(f"The following URL reached a Timeout: {url}")
            continue

        # Check the status code and skip if not 200 OK
        #print("Get", r.status_code, r.url)
        if r.status_code != 200:
            continue
        if "text/html" not in r.headers.get("Content-Type", ""): # check for HTML content type
            continue

        # Parse the page and find all links
        soup = BeautifulSoup(r.content, "html.parser")
        og_desc = soup.find("meta", attrs={"property": "og:description"})
        meta_desc = soup.find("meta", attrs={"name": "description"})
        '''
        description = ""
        for meta_tag in (og_desc, meta_desc):
            if meta_tag and meta_tag.get("content"):
                candidate = meta_tag.get("content").strip()
                if candidate:
                    description = candidate.lower()
                    break
        '''
        x=""
        description_tag=None
        main_node= soup.select_one('[class*="mainContent"]') or soup.find("main") or soup.find("article") or soup.body
        if main_node:
            description_tag= main_node.select_one('.mediumText.reviewText,[class*="description"],[data-testid="description"]')
            if description_tag:
                x=description_tag.get_text(separator= " ",strip= True)
        if description_tag and x!="":
            description=x
            print(f"description found {description}")
        else:
            og_desc = soup.find("meta", attrs={"property": "og:description"})
            meta_desc = soup.find("meta", attrs={"name": "description"}) 
            description = ""
            for meta_tag in (og_desc, meta_desc):
                if meta_tag and meta_tag.get("content"):
                    candidate = meta_tag.get("content").strip()
                    if candidate:
                        description = candidate
                        break

        print(f"Main_node: {main_node.get("class") if main_node else None}")
        if main_node:
            for tag in main_node.find_all(["nav", "header", "footer", "script", "style", "aside"]):
                tag.decompose()
            text= main_node.get_text (separator= " ", strip=True).lower()
        else:
            text= soup.get_text(separator = " ",strip= True).lower()
        title = soup.title.get_text(strip=True) if soup.title else "No title"
        #text_re= set(re.findall(r"[a-zäöüß0-9]+",text))

        documents.append({"title":title,"content": text,"description" : description, "url": url})
        
        for link in soup.select("a[href]"): 
            
            # Get the absolute URL of the link, and remove any fragment (the part after #)
            target, _ = urldefrag(urljoin(r.url, link["href"]))
            path = urlparse(target).path.lower()
            if any(p in path for p in unwanted):
                continue
            if (urlparse(target).netloc.lower() == server.lower() and target not in visited and target not in agenda):
                #print("Found ", target)
                agenda.append(target)
    return documents
                
