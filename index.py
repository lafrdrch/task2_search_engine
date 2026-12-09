import os, os.path
from whoosh.index import create_in
from whoosh.fields import *
from crawler import crawler

# Here, the structure of index entires is defined. You can add more fields with metadata, computed values etc.,

schema = Schema(title=TEXT(stored=True), content=TEXT(stored=True), description= TEXT(stored=True),url=ID(stored=True))

# Create an index in the directory indexdr (the directory must already exist!)
ix = create_in("indexwir", schema)
def index():

    writer = ix.writer()

    # now let's add some texts (=documents)
    root = "https://www.goodreads.com/genres"
    documents= crawler(root,1000)
    for doc in documents:
        writer.add_document(title=doc["title"],content = doc["content"],description = doc["description"],url=doc["url"])
    
    # write the index to the disk
    writer.commit()
    return ix


if __name__ == "__main__":
    ix=index()
    print(f"Number of documents in index: {ix.doc_count()}")