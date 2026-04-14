# Model Card: Sound & Story Music Recommender

---

## Model Overview

| Field | Details |
|---|---|
| **System Name** | Sound & Story Music Recommender |
| **Type** | Hybrid recommendation system (rule-based scoring + RAG + LLM) |
| **LLM Used** | Gemma 3 (`gemma-3-1b-it`) via Google Generative AI API |
| **Interface** | Command-line (CLI) |
| **Language** | Python 3.11 |

---

## Intended Use

### Primary Use
An entertainment-focused music recommendation tool for users who want to discover songs either by:
1. Describing their audio preferences (genre, energy, tempo, etc.)
2. Describing what they want a song's lyrics to be about

### Intended Users
- Casual music listeners looking for song discovery
- Students learning about applied AI, RAG systems, and recommendation engines

### Out-of-Scope Uses
- Production-grade music recommendation software
- Replacing professional music curation services
- Any application where high accuracy or reliability is required

---

## System Architecture

The system has two independent recommendation paths:

### Path 1: User Profile Scoring
A rule-based weighted scoring system. The user provides preference values across six dimensions. Each song in the dataset is scored against these preferences using fixed weights:

| Feature | Weight |
|---|---|
| Genre match | 0.35 |
| Energy | 0.25 |
| Valence | 0.18 |
| Danceability | 0.10 |
| Acousticness | 0.08 |
| Tempo | 0.04 |

Genre matching supports exact matches (full score) and related genre matches (half score) via a hand-curated genre adjacency map. Songs are filtered before scoring for `explicit` and `only_instrumental` preferences. Ties are broken by novelty distance. More different songs rank higher for variety.

No LLM is used in Path 1.

### Path 2: Lyric RAG
A retrieval-augmented generation pipeline:

1. The user enters a natural language description of desired lyric themes
2. The lyrics file is split into sections (one per song)
3. Each section is scored by keyword overlap with the query (stop words excluded, light stemming applied)
4. The top-scoring sections are retrieved
5. Each retrieved lyric snippet is sent to **Gemma 3** with a prompt asking it to summarize the lyrics and explain their connection to the user's description
6. Results are returned with song metadata, keyword score, and LLM explanation

---

## Data

### Songs Dataset
- **File:** `data/songs_new.csv`
- **Source:** Kaggle (Spotify song attributes dataset)
- **Size:** Large dataset with the following fields per song: `id`, `title`, `artists`, `genre`, `energy`, `tempo_bpm`, `valence`, `danceability`, `acousticness`, `instrumentalness`, `explicit`, `popularity`

### Lyrics Dataset
- **File:** `data/lyrics.md`
- **Source:** Manually curated first 27 songs from the CSV
- **Format:** Plain text, sections separated by blank lines; block index corresponds to song ID in the CSV
- **Size:** 25 unique songs (27 total blocks)

### Limitations of the Data
- The lyrics corpus is very small (27 entries). Queries on topics not represented in those songs will produce poor or misleading results.
- The lyrics and songs datasets are stored separately, making deduplication across both paths difficult. Duplicate songs can appear in Path 2 output.
- The lyric-to-song connection is index-based (position in file = song ID), which is brittle if either file is reordered.

---

## Performance & Known Issues

### Path 1
- Works reliably for well-defined preference profiles
- Genre scoring degrades gracefully for genres not in the adjacency map (scores 0 for genre component)
- The `explicit` field in the dataset was loaded incorrectly in earlier versions (`bool("False") == True`); this has been fixed

### Path 2: Known Limitations

**Prompt hallucination on unrelated queries:**
When the user's description has little overlap with available lyrics, Gemma 3 sometimes generates summaries that describe the *query* rather than the actual song. For example, a query about "going to space with friends" caused the model to describe love songs as if they were about space travel.

Prompt engineering mitigations have been applied (stricter instructions, response length limits) but the issue is not fully resolved.

**Loose keyword scoring:**
The retrieval score is a simple token hit count (excluding stop words). It does not capture semantic meaning, synonyms, or metaphors. A song about "heartbreak" will not match a query about "sadness" unless those exact tokens appear.

**Small corpus:**
With only 27 lyric blocks, many queries will return low-confidence results or force matches that are thematically weak.

---

## Ethical Considerations

- **Bias in scoring:** The genre adjacency map and feature weights were set manually and reflect one designer's assumptions about musical similarity. These may not generalize across cultures or listener preferences.
- **LLM outputs are not verified:** Gemma 3's explanations are generated without any factual grounding beyond the provided lyrics snippet. They should be treated as creative interpretation, not authoritative analysis.
- **Misuse risk:** Low. This is an entertainment tool with no sensitive data handling, no user profiling, and no persistent storage of user input.
- **Not suitable for serious use:** As noted in the README, the RAG component is simplified and error-prone. Do not integrate into serious production recommendation software.

---

## Caveats & Recommendations

- Use Path 1 for reliable, consistent recommendations
- Use Path 2 for exploration and entertainment; treat LLM explanations as creative, not factual
- Queries for Path 2 work best when they use concrete, literal language that is likely to appear directly in song lyrics (e.g. "rain", "love", "night") rather than abstract concepts
- The system requires a valid `GEMINI_API_KEY` environment variable for Path 2; Path 1 works without it
