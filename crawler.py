import requests
from bs4 import BeautifulSoup
from urllib.parse import urldefrag, urljoin, urlparse
import re

# where to start crawling
root = "https://www.goodreads.com"
server = urlparse(root).netloc

agenda = [root] # what to crawl next
visited = set() # what has already been crawled
index = {}
while agenda and len(visited) <=1000:
    url = agenda.pop()

    # Get the page
    r = requests.get(
        url,
        headers={"User-Agent": "AIWebPageCheck/1.0"},
        timeout=15,
    )

    # Check the status code and skip if not 200 OK
    print("Get", r.status_code, r.url)
    if r.status_code != 200:
        continue
    if "text/html" not in r.headers.get("Content-Type", ""): # check for HTML content type
        continue

    # Parse the page and find all links
    soup = BeautifulSoup(r.content, "html.parser")
    text= soup.get_text(separator = " ",strip= True).lower() 
    text_re= set(re.findall(r"[a-zäöüß0-9]+",text))
    for word in text_re:
        if 
    for link in soup.select("a[href]"): 

        # Get the absolute URL of the link, and remove any fragment (the part after #)
        target, _ = urldefrag(urljoin(r.url, link["href"]))
        if (urlparse(target).netloc.lower() == server.lower() and target not in visited):
            print("Found ", target)
            agenda.append(target)
            visited.add(target) # mark this URL as visited
    