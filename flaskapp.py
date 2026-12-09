from flask import Flask, request, render_template
from whoosh.qparser import MultifieldParser, FuzzyTermPlugin
from whoosh.index import open_dir
from whoosh.highlight import HtmlFormatter,WholeFragmenter
app = Flask(__name__)

#open the index as ix
ix = open_dir("indexwir")

#create a Multifield parser
parser=MultifieldParser(
    ["title","description","content"],   #search all fields
    schema=ix.schema,
    fieldboosts={        #to prioritize hits in title, then description, then content
        "title":4.0,
        "description":2.5,
        "content":0.5
    },
)
parser.add_plugin(FuzzyTermPlugin()) #add the fuzzy matching plugin so small typos still lead to a result


"""Homepage -> See home.html in templates folder"""
@app.route("/")
def home():
    return render_template('home.html')

"""Search page-> See search.html in templates folder"""
@app.route("/search")
def search():
    # Retrieving data
    search_result=[] #empty results list
    function_words= ["AND","OR","NOT","and","or","not"] #filter out words that fulfil a function in the query
    q=request.args.get("q", "").strip() # get the query
    with ix.searcher() as searcher:
        if q:
            """This block allows the fuzzy matching plug in to work."""
            qsplit=q.split() # to get all words from the query
            newq=[] #empty list for new query words
            for word in qsplit:
                if "~" not in word and word not in function_words: #if there is no tilde and it is not a function word we add the tilde
                    newq.append(word+"~")
                else:
                    newq.append(word)
            correct_q=" ".join(newq) #we join the list back to a string and use that to form the query 

            query = parser.parse(correct_q) #turn the query into an internal query depending on the schema,in this case searching content 
            
            results = searcher.search(query, limit=None) #No limit so that all results are displayed
            results.formatter = HtmlFormatter() #so we can display the highlights in html
            results.fragmenter= WholeFragmenter()

            
            for r in results: #for every search result
                excerpt = r.get("description") #get the description
                if not excerpt:  #if there was no description, use a shortened version of the full content
                    full_content = r.get("content") or ""
                    excerpt=full_content
                if len(excerpt) > 250:  #shorten it and add dots if the excerpt is longer than 250 
                    excerpt = excerpt[:250].strip()
                    excerpt += "..."
                #append everything to the search_result list so it can be displayed in html
                source_field = "description" if r.get("description") else "content" 
                highlighted = r.highlights(source_field, text=excerpt, top=1) #to highlight a hit in the description displayed
                excerpt = highlighted or excerpt
                search_result.append({"title": r.get("title"), "url": r.get("url"), "excerpt": excerpt})

    """
    These prints are useful for seeing if the index works or not. You can put them in to see what it looks like or ignore them.
    print("Number of Documents in Index:", ix.doc_count())
        with ix.reader() as reader:
            print("Number of unique terms in content:", len(list(reader.lexicon("content"))))
        #returns all documents in the index with title and url
        with ix.searcher() as searcher:
            for doc_num, fields in enumerate(searcher.documents()):
                print(doc_num, fields.get("title"), "->", fields.get("url"))  
    """
      

    #returns the html template  
    return render_template('search.html', rev=search_result, lastrev=q)

if __name__ == "__main__":
    app.run(debug=True)