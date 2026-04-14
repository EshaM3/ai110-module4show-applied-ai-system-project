class LyricRecommender():

    def __init__(self, llm_client=None, md_path=""):
        """
        llm_client: optional Gemini client for LLM based answers
        """
        self.llm_client = llm_client

        # Load lyrics into memory
        self.lyrics = self.load_lyrics(md_path)  # large text file

    # -----------------------------------------------------------
    # Document Loading
    # -----------------------------------------------------------

    def load_lyrics(self, md_path: str) -> str:
        """
        Loads lyrics from an md file.
        Required by src/main.py
        """
        with open(md_path, "r", encoding="utf8") as f:
            return f.read()
        
    # -----------------------------------------------------------
    # Token Normalization
    # -----------------------------------------------------------

    def _normalize(self, word):
        """
        Lowercase, strip punctuation, and apply simple stemming.
        """
        word = word.strip(",.!?:;\"'()[]").lower()
        if len(word) > 3 and word.endswith("s"):
            word = word[:-1]
        return word
    
    # -----------------------------------------------------------
    # Scoring and Retrieval
    # -----------------------------------------------------------

    STOP_WORDS = {
        # articles
        "a", "an", "the",
        # conjunctions
        "and", "but", "or", "nor", "so", "yet", "for",
        # prepositions
        "in", "on", "at", "to", "of", "up", "by", "as",
        "from", "with", "into", "onto", "upon", "about",
        "over", "under", "through", "between", "after", "before",
        # pronouns
        "i", "me", "my", "we", "us", "our",
        "you", "your", "he", "him", "his",
        "she", "her", "it", "its", "they", "them", "their",
        # common verbs
        "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did",
        "will", "would", "can", "could", "shall", "should",
        "may", "might", "must", "get", "got",
        # common filler words
        "that", "this", "these", "those", "what", "which",
        "who", "how", "when", "where", "why", "if", "then",
        "just", "not", "no", "all", "more", "than", "like",
        "there", "here", "now", "so", "out", "up", "down",
    }

    def score_song_lyrics(self, query, text):
        """
        Return a simple relevance score for how well the text matches the query.
        Stop words are ignored in both the query and the text.
        """
        counter = 0
        text_words = set(
            self._normalize(w) for w in text.split()
            if self._normalize(w) not in self.STOP_WORDS
        )
        for word in query.split():
            word = self._normalize(word)
            if word not in self.STOP_WORDS and word in text_words:
                counter += 1
        return counter

    def retrieve(self, query, top_k=5, min_score=2):
        """
        Use the index and scoring function to select top_k relevant document snippets.

        Returns a list of (filename, text) sorted by score descending.
        Sections scoring below min_score are excluded as insufficient evidence.
        """
        lyrics = self.lyrics

        # Score each section of the lyrics file
        scored = []
        sections = lyrics.split("\n\n")
        for i, section in enumerate(sections):
            section = section.strip()
            if not section:
                continue
            score = self.score_song_lyrics(query, section)
            if score >= min_score:
                scored.append((i, section, score))

        # Sort by score descending and return top_k as (id_, text)
        scored.sort(key=lambda x: x[2], reverse=True)
        return [(id_, text, score) for id_, text, score in scored][:top_k]
        
    # -----------------------------------------------------------
    # Answering
    # -----------------------------------------------------------

    # songs is a list of dictionaries
    def answer_rag(self, songs, query, top_k=5):
        """
        Uses retrieval to select snippets, then asks Gemini
        to generate an answer using only those snippets.
        """
        if self.llm_client is None:
            raise RuntimeError(
                "Using RAG to search by lyrics requires an LLM client. Provide a GeminiClient instance."
            )

        results = self.retrieve(query, top_k=top_k)
        ids = [r[0] for r in results]
        snippets = [r[1] for r in results]
        scores = [r[2] for r in results]

        song_lookup = {song['id']: song for song in songs}
        matched_songs = [
            {"title": song_lookup[id_]['title'], "artists": song_lookup[id_]['artists']}
            for id_ in ids
            if id_ in song_lookup
        ]

        if not snippets:
            return [], [], []

        explanations = self.llm_client.answer_from_snippets(query, snippets)

        return matched_songs, scores, explanations