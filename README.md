# task2_search_engine

This is our basic search engine with fuzzy matching. For our root website, we used www.goodreads.com/genres (The normal goodreads homepage lead to less interesting pages, therefore /genres).

To run the search engine, you need to run flaskapp.py. If you get 0 results, use one of the prints in the flaskapp and run it again to see if the index is filled. As we only have a relatively small index with ~800 documents, it is also on Github. If you run the flaskapp again and the print shows that the index is empty, you need to run the index.py file. There, in the crawler function, you can decide how many documents you want to have. An index of ~800 took around 20 mins to build. 

templates contains home.html and search.html for the html design of the app. 
crawler.py contains the crawler function, index.py is used to built the index.
flaskapp.py is the main programm
The indexwir folder contains a prebuilt ~800 document index.