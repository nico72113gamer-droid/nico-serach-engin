import json
import os
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer


def build_index():
    if not os.path.exists("web_cache.json"):
        print("❌ Error: Run crawler.py first to collect web pages!")
        return

    with open("web_cache.json", "r", encoding="utf-8") as f:
        database = json.load(f)

    urls = list(database.keys())
    documents = [data["text"] for data in database.values()]

    print(f" Indexing {len(documents)} documents...")

    # Vectorize the text data (converts phrases into numerical values)
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(documents)

    # Save index objects
    index_data = {
        "urls": urls,
        "database": database,
        "vectorizer": vectorizer,
        "matrix": tfidf_matrix,
    }

    with open("search_index.pkl", "wb") as f:
        pickle.dump(index_data, f)

    print(" Inverted index generated and saved to 'search_index.pkl'!")


if __name__ == "__main__":
    build_index()
