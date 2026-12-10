import os, os.path
from whoosh.index import create_in
from whoosh.fields import *
from crawler import crawler

# Defining the Whoosh index schema and allowing the values to be retrieved for search results 
schema = Schema(title=TEXT(stored=True), content=TEXT(stored=True), description= TEXT(stored=True),url=ID(stored=True))

ix = create_in("indexwir", schema) # Initializing an index in the directory indexwir

''' def index is the index function where we crawl pages starting from the root URL and add them to our Woosh index '''
def index():

    writer = ix.writer() #opening an index writer to add pages to the index

    root = "https://www.goodreads.com/genres" #defining our root URL as the goodreads-genre page
    
    documents= crawler(root,1000) #crawling up to 1000 pages
    
    #saving the crawled pages into the index with according title, content, description and URL
    for doc in documents:
        writer.add_document(title=doc["title"],content = doc["content"],description = doc["description"],url=doc["url"])
    
    # write the index to the disk
    writer.commit()
    return ix


if __name__ == "__main__":
    ix=index() # only running indexing when this file is started directly and not when its imported
    print(f"Number of documents in index: {ix.doc_count()}") #print the number of documents in the index