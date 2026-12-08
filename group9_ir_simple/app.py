import streamlit as st

from search_engine import SearchEngine


# ------------------------------------------------------------
# STEP 1: CONFIGURE THE STREAMLIT PAGE
# ------------------------------------------------------------
# Set the page title and use a wide layout for the search interface.
st.set_page_config(page_title="FIT Resource Finder", layout="wide")
# Apply a simple font style for the app.
st.markdown("<style>html, body, .stApp, .stApp *:not([data-testid='stIconMaterial']) "
            "{font-family: 'Times New Roman', Times, serif !important;}</style>", unsafe_allow_html=True)


# ------------------------------------------------------------
# STEP 2: LOAD THE SEARCH ENGINE (CACHED)
# ------------------------------------------------------------
@st.cache_resource
def load_engine():
    """Create and cache the SearchEngine so it is built only once."""
    # Step 2a: initialize the engine with the corpus CSV path.
    return SearchEngine("data/corpus.csv")


# ------------------------------------------------------------
# STEP 3: PREPARE DATA FOR THE UI
# ------------------------------------------------------------
# Step 3a: load the cached search engine instance.
engine = load_engine()
# Step 3b: get the document table for populating filter options.
docs = engine.docs

# ------------------------------------------------------------
# STEP 4: RENDER THE PAGE TITLE
# ------------------------------------------------------------
st.title("FIT Seminar, Workshop & Learning Resource Finder")

# ------------------------------------------------------------
# STEP 5: RENDER SIDEBAR FILTERS AND OPTIONS
# ------------------------------------------------------------
# Step 5a: show the filters header.
st.sidebar.header("Filters")
# Step 5b: let the user filter by resource type.
types = st.sidebar.multiselect("Resource type", sorted(docs["resource_type"].unique()))
# Step 5c: let the user filter by topic.
topics = st.sidebar.multiselect("Topic", sorted(docs["topic"].unique()))
# Step 5d: let the user enable/disable query expansion.
expand = st.sidebar.checkbox("Query expansion (synonyms + Malay)", value=True)
# Step 5e: let the user require all query words to appear (AND matching).
match_all = st.sidebar.checkbox("Result must contain ALL my words (AND)")

# ------------------------------------------------------------
# STEP 6: ACCEPT THE USER QUERY
# ------------------------------------------------------------
# Step 6a: show the search input box.
query = st.text_input("Search", placeholder="e.g. phishing emails", label_visibility="collapsed")

# ------------------------------------------------------------
# STEP 7: RUN SEARCH AND DISPLAY RESULTS
# ------------------------------------------------------------
# Step 7a: only run search when the user has entered a query.
if query:
    # Step 7b: execute the search with the selected filters/options.
    results, used_words = engine.search(query, types, topics, expand, match_all)
    # Step 7c: show the number of results found.
    st.write(f"{len(results)} results")
    # Step 7d: show a helpful message when there are no matches.
    if not results:
        st.warning("No results. The system does not correct spelling, so check your spelling "
                   "or try a related word.")
    # Step 7e: display each ranked result as a card.
    for r in results:
        # Step 7f: create a bordered container for one result.
        with st.container(border=True):
            # Step 7g: show rank and title.
            st.markdown(f"**{r['rank']}. {r['title']}**")
            # Step 7h: show metadata and BM25 score.
            st.caption(f"{r['doc_id']}  |  {r['resource_type']}  |  {r['topic']}  |  {r['date']}  |  "
                       f"{r['unit']}  |  score {r['score']}")
            # Step 7i: show the snippet with matched terms highlighted.
            st.markdown(r["snippet"])
