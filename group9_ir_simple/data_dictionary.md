# Group 9 - Corpus description and data dictionary

**File:** `data/corpus.csv` (UTF-8, 25 records, DocIDs R001 to R025)
**Faculty:** Faculty of Information Technology (FIT), UNISSA

## Corpus description
25 records describing seminars, workshops, handouts, tutorial notes and presentation summaries, dated one per day from 2026-11-10 (R001) to 2026-12-04 (R025).
All records are **student-written**: they look realistic but are not real FIT events, and nothing is copied from any source. The dates are assigned in order, one per day, and are not real event dates. Speakers are given as units or roles (for example "FIT Cybersecurity Lab"), never personal names. Three guest-speaker units (RTB, BIBD, Brunei Police IT Unit) use real organisation names only as plausible examples: those organisations did not take part and the events are invented. The `source_type` column says "Student written" on every row.

| Resource type | Records | Topic | Records |
|---|---|---|---|
| Workshop | 7 | Cybersecurity | 4 |
| Seminar | 7 | Data Science | 4 |
| Tutorial Notes | 5 | Artificial Intelligence | 4 |
| Presentation Summary | 3 | Media Technology | 3 |
| Handout | 3 | Web Development | 3 |
| | | Islamic FinTech | 3 |
| | | Software Engineering | 2 |
| | | Networking | 1 |
| | | Research Methods | 1 |

## Fields
| Field | Description | Example | Used for |
|---|---|---|---|
| doc_id | Unique DocID | R002 | Identifying results, evaluation |
| title | Title of the resource | Phishing Awareness | Searched (counted 3 times), shown |
| topic | Broad subject area | Cybersecurity | Searched, filter |
| resource_type | Workshop, Seminar, Tutorial Notes, Handout or Presentation Summary | Seminar | Searched, filter, shown |
| date | Date assigned to the record (YYYY-MM-DD); not a real event date | 2026-11-11 | Searched (written as 11 November 2026), shown |
| speaker_or_unit | Organising unit or role | FIT Cybersecurity Lab | Shown |
| programme | Target programme | Information Technology | Stored, not searched |
| language | Language of the record | English | Stored, not searched (all English) |
| source_type | Where the record comes from | Student written | Transparency |
| keywords | Comma-separated keywords | phishing, awareness | Searched (counted 2 times) |
| summary | One or two short, simple sentences in our own words | A seminar about phishing emails and fake messages. | Searched, snippet |

## Limits of the corpus
Small (25 records), one language (English), synthetic. Results show how the system behaves, not what FIT actually offers.
