import requests
from bs4 import BeautifulSoup
from urllib.parse import urldefrag, urljoin, urlparse


"""
def crawler is the crawler function, that is called upon in the index
arguments are root and crawllimit, set in the index, determining the start url and how many pages it crawls
returns documents, a list containing title, content, description and url of all the pages
"""

def crawler (root, crawllimit): 
    # to get the root server to limit crawling to it
    server = urlparse(root).netloc 

    #a list of url parts we wanted to exclude in our search because we got only those pages in the beginning
    unwanted= ["/about","/jobs","/adprefs",
               "/ccbaprefs","/help","/user",
               "/advertisers","/review","/ap/signin",
               "/ap/register"] 
    
    agenda = [root] # what to crawl next
    visited = set() # what has already been crawled
    documents= []  #empty document list
    while agenda and len(visited) <=crawllimit: #as long as there is an agenda and the visited pages are fewer than the crawllimit we set
        url = agenda.pop(0)# get the oldest element of the agenda
        visited.add(url) #add that url to visited

        # Get the page
        try:
            r = requests.get(
                url,
                headers={"User-Agent": "AIWebPageCheck/1.0"},
                timeout=15,
            )
        except requests.exceptions.Timeout:  #if getting the page does not work because of a request exception, continue
            print(f"The following URL reached a Timeout: {url}")
            continue

        # Check the status code and skip if not 200 OK
        if r.status_code != 200:
            continue

        # check for HTML content type
        if "text/html" not in r.headers.get("Content-Type", ""): 
            continue

        # Parse the page and find all links
        soup = BeautifulSoup(r.content, "html.parser")

        """
        The next part is for filtering out the description and important content of the page.
        This is, in some parts, specific to the goodreads pages. For example, every page has the menu and navigation, 
        leading to all the pages becoming results later on, even if the specific page content is not relevant.
        Because of Fallback values etc, this should however work for other pages as well
        """
        #initialize x and description_tag with empty values
        x="" 
        description_tag=None
        #initialize the main_node(The important node, under which the relevant content is) by filtering for mainContent or main or article in the soup, if these are not found, use the body
        main_node= soup.select_one('[class*="mainContent"]') or soup.find("main") or soup.find("article") or soup.body

        """
        This part searches for a description part in the main node and uses it to fill the document description
        """
        if main_node:
            #search main_node for one of these tags(relevant in goodreads html)
            description_tag= main_node.select_one('.mediumText.reviewText,[class*="description"],[data-testid="description"]') 
            #if a description tag was found, get the description text as x
            if description_tag: 
                x=description_tag.get_text(separator= " ",strip= True)
        #if there is a description tag and x is not an empty string, set description as x
        if description_tag and x!="":
            description=x
            #This print is useful for debugging and seeing if there are actual descriptions found
            print(f"description found {description}")
        #if there was no description tag fallback option to search for other description tags outside of main_node and use that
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
        #Useful print for debugging to see if a Main_node was found and what tag it was
        print(f"Main_node: {main_node.get("class") if main_node else None}")
        """
        The next part goes through the main_node to find all "irrelevant" info that is on a lot of pages 
        without really being a part of the content. It decomposes those tags and saves the rest of the content as the text
        If there is no main_node it simply uses all text of the page. Text corresponds to the content in the index.
        """
        if main_node:
            for tag in main_node.find_all(["nav", "header", "footer", "script", "style", "aside"]):
                tag.decompose()
            text= main_node.get_text (separator= " ", strip=True).lower()
        else:
            text= soup.get_text(separator = " ",strip= True).lower()
        #getting the title of the page
        title = soup.title.get_text(strip=True) if soup.title else "No title"
       
        #append title, content, description and url to documents
        documents.append({"title":title,"content": text,"description" : description, "url": url})

        """
        This block adds the links that were found on the page to the agenda if they are on the same server and were not yet 
        visited and are not already in the agenda
        """
        for link in soup.select("a[href]"): 
            
            # Get the absolute URL of the link, and remove any fragment (the part after #)
            target, _ = urldefrag(urljoin(r.url, link["href"]))
            path = urlparse(target).path.lower()
            if any(p in path for p in unwanted): #filter out the pages with the unwanted paths defined earlier
                continue
            if (urlparse(target).netloc.lower() == server.lower() and target not in visited and target not in agenda):
                agenda.append(target)
    
    return documents
                
'''
This was our first search function with a manual index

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