import os, os.path
from whoosh.index import create_in
from whoosh.fields import *
from crawler import crawler

# Here, the structure of index entires is defined. You can add more fields with metadata, computed values etc.,
# and use them for searching and ranking. 
# We only use a title and a text.
#
# The "stored" attribute is used for all parts that we want to be able to fully retrieve from the index
#
schema = Schema(title=TEXT(stored=True), content=TEXT(stored=True), description= TEXT(stored=True),url=ID(stored=True))

# Create an index in the directory indexdr (the directory must already exist!)
ix = create_in("indexwir", schema)
def index():

    writer = ix.writer()

    # now let's add some texts (=documents)
    root = "https://www.goodreads.com/genres"
    documents= crawler(root,100)
    for doc in documents:
        writer.add_document(title=doc["title"],content = doc["content"],description = doc["description"],url=doc["url"])
    '''
    writer.add_document(title=u"First document", content=u"This is the first document we've added!")
    writer.add_document(title=u"Second document", content=u"The second one is even more interesting!")
    writer.add_document(title=u"Songtext", content=u"Music was my first love and it will be the last")
    '''
    # write the index to the disk
    writer.commit()
    return ix

'''
# Retrieving data
from whoosh.qparser import QueryParser
with ix.searcher() as searcher:
    # find entries with the words 'first' AND 'last'
    query = QueryParser("content", ix.schema).parse("Romantic")
    results = searcher.search(query)

    # print all results
    print(f"Your search got {len(results)} search results")
    for r in results:
        print(r)

print("Anzahl Dokumente im Index:", ix.doc_count())
with ix.reader() as reader:
    print("Anzahl eindeutiger Terme in content:", len(list(reader.lexicon("content"))))

with ix.searcher() as searcher:
    for doc_num, fields in enumerate(searcher.documents()):
        print(doc_num, fields.get("title"), "->", fields.get("url"))
        
      ''' 
if __name__ == "__main__":
    ix=index()
    print(f"Number of documents in index: {ix.doc_count()}")