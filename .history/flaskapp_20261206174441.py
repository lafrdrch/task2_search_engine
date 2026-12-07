from flask import Flask, request, render_template

app = Flask(__name__)

lastrev="none"

@app.route("/")
def home():
    return render_template('home.html')
    return render_template("index.html", query="", results=[], has_searched=False)

@app.route("/search")
def search():
    global lastrev
    rev = request.args['rev'][::-1]
    resp= render_template('search.html', rev=rev, lastrev=lastrev)
    lastrev=rev
    return resp

if __name__ == "__main__":
    app.run(debug=True)