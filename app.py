import pickle
from flask import Flask, render_template, request
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)


def load_index():
    try:
        with open("search_index.pkl", "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return None


@app.route("/", methods=["GET"])
def home():
    query = request.args.get("q", "").strip()
    index_data = load_index()

    if not index_data:
        return (
            "<h3>Index not found. Please run crawler.py and indexer.py first!</h3>"
        )

    results = []

    if query:
        vectorizer = index_data["vectorizer"]
        tfidf_matrix = index_data["matrix"]
        urls = index_data["urls"]
        database = index_data["database"]

        # Convert search query into the same mathematical space as documents
        query_vec = vectorizer.transform([query])

        # Compute ranking similarity scores
        scores = cosine_similarity(query_vec, tfidf_matrix).flatten()

        # Sort matches based on highest score first
        ranked_indices = scores.argsort()[::-1]

        for idx in ranked_indices:
            if scores[idx] > 0:  # Only display relevant documents
                url = urls[idx]
                snippet = (
                    database[url]["text"][:200] + "..."
                )  # Quick descriptive excerpt
                results.append(
                    {"title": database[url]["title"], "url": url, "snippet": snippet}
                )

    return render_template("index.html", query=query, results=results)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
