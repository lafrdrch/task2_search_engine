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
    q=request.args.get("q", "").strip()
    with ix.searcher() as searcher:
        if q:
            query = QueryParser("content", ix.schema).parse(q)
            results = searcher.search(query, limit=None)

            # print all results
            print(f"Your search got {len(results)} search results")
            
            for r in results:
                excerpt = r.get("description") #results.highlighter.highlight_hit(r, "content")
                if len(excerpt) > 250:
                    excerpt = excerpt[:250].strip()
                    excerpt += "..."
                if not excerpt:
                    full_content = r.get("content") or ""
                    excerpt = full_content[:250].strip()
                    if len(full_content) > 250:
                        excerpt += "..."
            
                search_result.append({"title": r.get("title"), "url": r.get("url"), "excerpt": excerpt})

    print("Anzahl Dokumente im Index:", ix.doc_count())
    with ix.reader() as reader:
        print("Anzahl eindeutiger Terme in content:", len(list(reader.lexicon("content"))))

    with ix.searcher() as searcher:
        for doc_num, fields in enumerate(searcher.documents()):
            print(doc_num, fields.get("title"), "->", fields.get("url"))     
    return render_template('search.html', rev=search_result, lastrev=q)

if __name__ == "__main__":
    app.run(debug=True)