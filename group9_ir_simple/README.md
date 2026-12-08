# TD2309 Group 9 - Seminar, Workshop and Learning Resource Finder

A small search engine for FIT seminars, workshops, handouts and tutorial notes.
Members: Hakeem (25B1632), Syahmi (25B1207), Safwan (23B0705)

## Install and run
Needs Python 3.9 or newer.

**Easiest way on Windows:** double-click `run_app.bat` in this folder. It installs the requirements and starts the app, and you do not have to type anything. The manual steps below do the same thing.

**Where to type these commands:** in a terminal opened inside this folder.
* Windows: open the folder in File Explorer, click the address bar, type `cmd`, press Enter.
* Mac: right-click the folder in Finder and choose "New Terminal at Folder" (or open Terminal and type `cd ` then drag the folder into the window).
* VS Code: open the folder, then Terminal > New Terminal.

```
pip install -r requirements.txt
streamlit run app.py
```
Run it from inside this folder (it reads `data/corpus.csv`). Streamlit prints an address and normally opens your browser by itself. If it does not, copy this address into your browser, without any brackets or full stops after it:

```
http://localhost:8501
```

The address only works on the same computer that is running the command, and only while the terminal window stays open.

To print the evaluation in the terminal instead: `python evaluate.py`

### If the page does not open
1. **Read the terminal.** An error there means the app did not start. Fix that first.
2. **`streamlit` is not recognised:** run `python -m streamlit run app.py` instead (on Mac/Linux, `python3 -m streamlit run app.py`).
3. **`No module named ...`:** run `pip install -r requirements.txt` again (or `python -m pip install -r requirements.txt`).
4. **`FileNotFoundError: data/corpus.csv`:** you are in the wrong folder. `cd` into the folder that contains `app.py` and run it again.
5. **Port already in use, or the page still will not load:** run `python -m streamlit run app.py --server.port 8502`, then open `http://localhost:8502`.
6. **Running on a school or remote computer:** open the address on that same computer, not on your own laptop.

## Files
| File | What it is |
|---|---|
| `search_engine.py` | The search engine: preprocessing, inverted index, BM25 ranking, filters, query expansion, snippets |
| `app.py` | The Streamlit web page |
| `evaluate.py` | Evaluation (Precision@5, Recall@10, MAP) |
| `data/corpus.csv` | The 25 documents |
| `data/eval_queries.json` | 12 test queries and which documents are relevant |
| `data_dictionary.md` | Description of the corpus and its fields |
| `results/` | Created by `evaluate.py` when you run it (not needed to run the system) |
| `GUIDELINES.md` | How to explain our work and code in the presentation, plus the demo script |
| `run_app.bat` | Windows: double-click to install and start the app |

## What it can do
* Keyword search, best match first (BM25)
* Filters by resource type and topic (sidebar)
* "Must contain ALL my words" option (AND search)
* Query expansion: a small synonym list and a few Malay words
* Results show DocID, title, type, topic, date, unit, score and a snippet with matching words in bold
* One simple search page. The evaluation results are printed by `python evaluate.py`

## Corpus format
`data/corpus.csv` needs the columns: `doc_id, title, topic, resource_type, date, speaker_or_unit, programme, language, source_type, keywords, summary`.
If you change the corpus, update `data/eval_queries.json` too, because it refers to DocIDs.

## Known limitations
* No spelling correction (`wireshak` finds nothing).
* Only exact words after stemming are matched: the system does not understand meaning.
* The synonym and Malay lists are tiny and hand-written.
* Small, synthetic, English-only corpus; no phrase search.
