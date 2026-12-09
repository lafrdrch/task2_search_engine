from flask import Flask, request, render_template
from whoosh.qparser import QueryParser
from whoosh.index import open_dir
app = Flask(__name__)

#open the index as ix
ix = open_dir("indexwir")

#Homepage -> See home.html in templates folder
@app.route("/")
def home():
    return render_template('home.html')

#Search page-> See search.html in templates folder
@app.route("/search")
def search():
    # Retrieving data
    search_result=[] #empty results list
    q=request.args.get("q", "").strip() # get the query
    with ix.searcher() as searcher:
        if q:
            query = QueryParser("content", ix.schema).parse(q) #turn the query into an internal query depending on the schema,in this case searching content 
            results = searcher.search(query, limit=None) #No limit so that all results are displayed

            """maybe ignore this!!!"""
            #print(f"Your search got {len(results)} search results") 
            
            for r in results: #for every search result
                excerpt = r.get("description") #get the description
                if len(excerpt) > 250:  #shorten it and add dots if the excerpt is longer than 250 
                    excerpt = excerpt[:250].strip()
                    excerpt += "..."
                if not excerpt:  #if there was no description, use a shortened version of the full content
                    full_content = r.get("content") or ""
                    excerpt = full_content[:250].strip()
                    if len(full_content) > 250:
                        excerpt += "..."
                #append everything to the search_result list so it can be displayed in html
                search_result.append({"title": r.get("title"), "url": r.get("url"), "excerpt": excerpt})

    """
    These prints are useful for seeing if the index works or not. You can put them in to see what it looks like or ignore them.
    """
    
    print("Number of Documents in Index:", ix.doc_count())
    with ix.reader() as reader:
        print("Number of unique terms in content:", len(list(reader.lexicon("content"))))
    #returns all documents in the index with title and url
    with ix.searcher() as searcher:
        for doc_num, fields in enumerate(searcher.documents()):
            print(doc_num, fields.get("title"), "->", fields.get("url"))   

    #returns the html template  
    return render_template('search.html', rev=search_result, lastrev=q)

if __name__ == "__main__":
    app.run(debug=True)