import math
import re

import pandas as pd
from nltk.stem import PorterStemmer


# ------------------------------------------------------------
# STEP 1: SET BM25 PARAMETERS
# ------------------------------------------------------------
# k1 controls term-frequency saturation; b controls length normalization.
K1 = 1.5
B = 0.75

# ------------------------------------------------------------
# STEP 2: DEFINE STOPWORDS
# ------------------------------------------------------------
# Common words that are removed because they usually do not help retrieval.
STOPWORDS = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "i", "in", "into",
             "is", "it", "of", "on", "or", "that", "the", "their", "this", "to", "was", "what", "with",
             "about", "can", "do", "my", "me", "using", "use", "who", "which", "will", "your"}

# ------------------------------------------------------------
# STEP 3: DEFINE QUERY EXPANSION TERMS
# ------------------------------------------------------------
# Maps a query term to related words/synonyms (including simple Malay-English links).
EXPANSIONS = {
    "fraud": "phishing scam", "scam": "phishing", "cyber": "cybersecurity",
    "chatgpt": "generative ai", "llm": "generative ai", "ai": "artificial intelligence",
    "bengkel": "workshop", "ceramah": "seminar", "keselamatan siber": "cybersecurity",
    "kecerdasan buatan": "artificial intelligence", "pangkalan data": "database",
    "kewangan islam": "islamic fintech", "etika": "ethics", "rangkaian": "network",
}

# ------------------------------------------------------------
# STEP 4: CREATE THE STEMMER
# ------------------------------------------------------------
# PorterStemmer reduces words to their root/stem form (e.g., "retrieval" -> "retriev").
stemmer = PorterStemmer()


# ------------------------------------------------------------
# STEP 5: PREPROCESS TEXT
# ------------------------------------------------------------
def preprocess(text):
    """Lowercase, tokenize, remove stopwords, and stem the text."""
    # Step 5a: convert text to lowercase for case-insensitive matching.
    text = text.lower()
    # Step 5b: extract alphanumeric tokens using a regular expression.
    words = re.findall(r"[a-z0-9]+", text)
    # Step 5c: remove stopwords from the token list.
    words = [w for w in words if w not in STOPWORDS]
    # Step 5d: stem each remaining token and return the processed list.
    return [stemmer.stem(w) for w in words]


# ------------------------------------------------------------
# STEP 6: DEFINE THE SEARCH ENGINE CLASS
# ------------------------------------------------------------
class SearchEngine:
    def __init__(self, csv_path="data/corpus.csv"):
        """Load the corpus and build the inverted index."""
        # Step 6a: read the document corpus from CSV into a DataFrame.
        self.docs = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
        # Step 6b: initialize the inverted index and document-length store.
        self.index = {}
        self.doc_len = {}

        # Step 6c: loop through each document to build index statistics.
        for _, doc in self.docs.iterrows():
            # Step 6d: combine searchable fields (title/keywords are weighted by repetition).
            text = " ".join([doc["title"]] * 3 + [doc["keywords"]] * 2 + [doc["topic"], doc["resource_type"], pd.to_datetime(doc["date"]).strftime("%d %B %Y"), doc["summary"]])
            # Step 6e: preprocess the combined document text into tokens.
            words = preprocess(text)
            # Step 6f: store the document length (number of tokens).
            self.doc_len[doc["doc_id"]] = len(words)
            # Step 6g: update the inverted index with term frequencies for this document.
            for w in words:
                self.index.setdefault(w, {})
                self.index[w][doc["doc_id"]] = self.index[w].get(doc["doc_id"], 0) + 1

        # Step 6h: store total number of documents (N).
        self.N = len(self.docs)
        # Step 6i: compute average document length (avgdl) for BM25 normalization.
        self.avg_len = sum(self.doc_len.values()) / self.N

    # ------------------------------------------------------------
    # STEP 7: CALCULATE BM25 SCORES
    # ------------------------------------------------------------
    def bm25(self, query_words, candidates):
        """Score candidate documents against the query using BM25."""
        # Step 7a: create a dictionary to accumulate scores per document.
        scores = {}
        # Step 7b: process each unique query term.
        for w in set(query_words):
            # Step 7c: skip terms that do not appear in the index.
            if w not in self.index:
                continue
            # Step 7d: get document frequency (n) for the term.
            n = len(self.index[w])
            # Step 7e: compute the IDF component for the term.
            idf = math.log(1 + (self.N - n + 0.5) / (n + 0.5))
            # Step 7f: add this term's contribution for each candidate document containing it.
            for doc_id, tf in self.index[w].items():
                # Step 7g: only score documents that pass the current filters/candidate set.
                if doc_id in candidates:
                    # Step 7h: compute the length normalization factor.
                    length_part = 1 - B + B * self.doc_len[doc_id] / self.avg_len
                    # Step 7i: compute the BM25 term score and add it to the document total.
                    score = idf * tf * (K1 + 1) / (tf + K1 * length_part)
                    scores[doc_id] = scores.get(doc_id, 0) + score
        # Step 7j: return the final score map.
        return scores

    # ------------------------------------------------------------
    # STEP 8: EXPAND THE QUERY
    # ------------------------------------------------------------
    def expand(self, query):
        """Add related expansion terms when known keywords appear in the query."""
        # Step 8a: normalize the query into a padded token string for whole-word matching.
        padded = f" {' '.join(re.findall(r'[a-z0-9]+', query.lower()))} "
        # Step 8b: collect expansion values for any matching keys.
        extra = [value for key, value in EXPANSIONS.items() if f" {key} " in padded]
        # Step 8c: append expansions to the original query (or return it unchanged).
        return query + " " + " ".join(extra) if extra else query

    # ------------------------------------------------------------
    # STEP 9: SEARCH AND RANK DOCUMENTS
    # ------------------------------------------------------------
    def search(self, query, resource_types=None, topics=None, expand=False, match_all=False, top_k=10):
        """Run the full retrieval pipeline: filter, preprocess, score, and rank."""
        # Step 9a: start with all documents as candidates.
        candidates = set(self.docs["doc_id"])
        # Step 9b: filter candidates by selected resource types (if any).
        if resource_types:
            candidates &= set(self.docs[self.docs["resource_type"].isin(resource_types)]["doc_id"])
        # Step 9c: filter candidates by selected topics (if any).
        if topics:
            candidates &= set(self.docs[self.docs["topic"].isin(topics)]["doc_id"])

        # Step 9d: preprocess the original query terms.
        original_words = preprocess(query)
        # Step 9e: optionally expand the query before preprocessing for scoring.
        query_words = preprocess(self.expand(query)) if expand else original_words

        # Step 9f: if AND mode is enabled, keep only docs containing every original query term.
        if match_all:
            for w in set(original_words):
                candidates &= set(self.index.get(w, {}))

        # Step 9g: compute BM25 scores for the remaining candidates.
        scores = self.bm25(query_words, candidates)
        # Step 9h: sort documents by score (descending) and keep the top_k results.
        ranked = sorted(scores.items(), key=lambda item: -item[1])[:top_k]

        # Step 9i: build the result records to return to the UI/evaluator.
        results = []
        for rank, (doc_id, score) in enumerate(ranked, 1):
            # Step 9j: look up the full document row for display fields.
            doc = self.docs[self.docs["doc_id"] == doc_id].iloc[0]
            # Step 9k: append a formatted result dictionary.
            results.append({"rank": rank, "doc_id": doc_id, "title": doc["title"],
                            "resource_type": doc["resource_type"], "topic": doc["topic"],
                            "date": doc["date"], "unit": doc["speaker_or_unit"],
                            "score": round(score, 3), "snippet": self.snippet(doc["summary"], query_words)})
        # Step 9l: return ranked results and the processed query words.
        return results, query_words

    # ------------------------------------------------------------
    # STEP 10: BUILD A RESULT SNIPPET
    # ------------------------------------------------------------
    def snippet(self, summary, query_words):
        """Create a short summary snippet and bold words that match the query."""
        # Step 10a: take the first 25 words of the summary.
        words = summary.split()[:25]
        # Step 10b: prepare the output word list.
        shown = []
        # Step 10c: bold a word if its stem matches any query term stem.
        for word in words:
            stems = preprocess(word)
            shown.append(f"**{word}**" if stems and stems[0] in query_words else word)
        # Step 10d: join the snippet and add ellipsis when the summary was truncated.
        return " ".join(shown) + (" ..." if len(summary.split()) > 25 else "")
