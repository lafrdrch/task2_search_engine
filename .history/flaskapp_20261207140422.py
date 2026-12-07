from flask import Flask, request, render_template
from whoosh.qparser import QueryParser
from whoosh.index import open_dir
app = Flask(__name__)

ix = open_dir("indexwir")

@app.route("/")
def home():
    return render_template('home.html')

@app.route("/search")
def search():
    # Retrieving data
    search_result=[]
    with ix.searcher() as searcher:
        # find entries with the words 'first' AND 'last'
        query = QueryParser("content", ix.schema).parse("Romantic")
        results = searcher.search(query)

        # print all results
        print(f"Your search got {len(results)} search results")
        for r in results:
            search_result.append({"title": r.get("title"), "url": r.get("url")})

    print("Anzahl Dokumente im Index:", ix.doc_count())
    with ix.reader() as reader:
        print("Anzahl eindeutiger Terme in content:", len(list(reader.lexicon("content"))))

    with ix.searcher() as searcher:
        for doc_num, fields in enumerate(searcher.documents()):
            print(doc_num, fields.get("title"), "->", fields.get("url"))
    resp = render_template('search.html', rev=search_result, lastrev="idk")        
    return render_template('search.html', rev=search_result, lastrev="idk")

if __name__ == "__main__":
    app.run(debug=True)