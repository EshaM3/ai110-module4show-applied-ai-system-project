import sys
import pytest
from unittest.mock import MagicMock, patch

# google.generativeai crashes at import time on this machine due to an IPython
# version conflict. Mock the entire package before llm_client is imported so
# the import succeeds and we can test GeminiClient in isolation.
sys.modules.setdefault("google", MagicMock())
sys.modules.setdefault("google.generativeai", MagicMock())

from src.lyric_recommender import LyricRecommender
from src.llm_client import GeminiClient


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def make_recommender(lyrics="", llm_client=None):
    """Construct a LyricRecommender without hitting the filesystem."""
    with patch.object(LyricRecommender, "load_lyrics", return_value=lyrics):
        return LyricRecommender(llm_client=llm_client, md_path="fake.md")


SAMPLE_LYRICS = (
    "rain falls on the city\ndark streets and neon lights\n"
    "\n"
    "love lost in the ocean\nwaves crash on the shore\n"
    "\n"
    "rain soaks through my jacket\ncold night and empty roads\nrain again tonight\n"
)


# ─────────────────────────────────────────────────────────────
# _normalize
# ─────────────────────────────────────────────────────────────

class TestNormalize:
    def setup_method(self):
        self.rec = make_recommender()

    def test_lowercases(self):
        assert self.rec._normalize("HELLO") == "hello"

    def test_strips_punctuation(self):
        assert self.rec._normalize("hello,") == "hello"
        assert self.rec._normalize("(world!)") == "world"
        assert self.rec._normalize('"quoted"') == "quoted"

    def test_strips_trailing_s_for_long_words(self):
        assert self.rec._normalize("nights") == "night"
        assert self.rec._normalize("dreams") == "dream"

    def test_no_stem_for_short_words(self):
        # words ≤ 3 chars are not stemmed
        assert self.rec._normalize("as") == "as"
        assert self.rec._normalize("bus") == "bus"


# ─────────────────────────────────────────────────────────────
# score_song_lyrics
# ─────────────────────────────────────────────────────────────

class TestScoreSongLyrics:
    def setup_method(self):
        self.rec = make_recommender()

    def test_returns_zero_for_no_match(self):
        assert self.rec.score_song_lyrics("ocean waves", "city lights and rain") == 0

    def test_counts_matching_keywords(self):
        score = self.rec.score_song_lyrics("rain city night", "walking through the rain in the city")
        assert score == 2  # "rain" and "city" match; "night" does not

    def test_ignores_stop_words_in_query(self):
        score = self.rec.score_song_lyrics("the in", "walking in the rain")
        assert score == 0

    def test_ignores_stop_words_in_text(self):
        score = self.rec.score_song_lyrics("rain", "and the rain")
        assert score == 1

    def test_case_insensitive(self):
        assert self.rec.score_song_lyrics("Rain", "heavy RAIN falling") == 1

    def test_stemming_allows_match(self):
        # "night" in query matches "nights" in text after both are normalized
        assert self.rec.score_song_lyrics("night", "dark nights and cold dreams") == 1


# ─────────────────────────────────────────────────────────────
# retrieve
# ─────────────────────────────────────────────────────────────

class TestRetrieve:
    def setup_method(self):
        self.rec = make_recommender(lyrics=SAMPLE_LYRICS)

    def test_returns_list_of_tuples(self):
        results = self.rec.retrieve("rain city", min_score=1)
        assert isinstance(results, list)
        for item in results:
            assert len(item) == 3  # (id, text, score)

    def test_sorted_by_score_descending(self):
        results = self.rec.retrieve("rain", min_score=1)
        scores = [r[2] for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_respects_min_score(self):
        results = self.rec.retrieve("rain", min_score=99)
        assert results == []

    def test_respects_top_k(self):
        results = self.rec.retrieve("rain", top_k=1, min_score=1)
        assert len(results) <= 1

    def test_empty_lyrics_returns_empty(self):
        rec = make_recommender(lyrics="")
        assert rec.retrieve("rain") == []

    def test_higher_scoring_section_ranks_first(self):
        results = self.rec.retrieve("rain", min_score=1)
        assert results[0][2] >= results[-1][2]


# ─────────────────────────────────────────────────────────────
# answer_rag
# ─────────────────────────────────────────────────────────────

class TestAnswerRag:
    # Section indices 0, 1, 2 match song ids so song lookup works
    SONGS = [
        {"id": 0, "title": "Rainy Days",  "artists": "Artist A"},
        {"id": 1, "title": "Ocean Song",  "artists": "Artist B"},
        {"id": 2, "title": "Cold Roads",  "artists": "Artist C"},
    ]

    def setup_method(self):
        self.rec = make_recommender(lyrics=SAMPLE_LYRICS)

    def test_raises_without_llm_client(self):
        with pytest.raises(RuntimeError, match="LLM client"):
            self.rec.answer_rag(self.SONGS, "rain")

    def test_returns_empty_lists_when_no_snippets_found(self):
        mock_llm = MagicMock()
        rec = make_recommender(lyrics=SAMPLE_LYRICS, llm_client=mock_llm)
        matched, scores, explanations = rec.answer_rag(self.SONGS, "xyzxyz", top_k=5)
        assert matched == []
        assert scores == []
        assert explanations == []
        mock_llm.answer_from_snippets.assert_not_called()

    def test_returns_three_lists(self):
        mock_llm = MagicMock()
        mock_llm.answer_from_snippets.return_value = ["explanation"]
        rec = make_recommender(lyrics=SAMPLE_LYRICS, llm_client=mock_llm)
        result = rec.answer_rag(self.SONGS, "rain night", top_k=5)
        assert len(result) == 3
        matched, scores, explanations = result
        assert isinstance(matched, list)
        assert isinstance(scores, list)
        assert isinstance(explanations, list)

    def test_matched_songs_contain_title_and_artists(self):
        mock_llm = MagicMock()
        mock_llm.answer_from_snippets.return_value = ["exp"]
        rec = make_recommender(lyrics=SAMPLE_LYRICS, llm_client=mock_llm)
        matched, _, _ = rec.answer_rag(self.SONGS, "rain night", top_k=5)
        for song in matched:
            assert "title" in song
            assert "artists" in song

    def test_llm_called_with_snippets(self):
        # "rain night" scores 2 on section 2, meeting default min_score=2
        mock_llm = MagicMock()
        mock_llm.answer_from_snippets.return_value = ["exp"]
        rec = make_recommender(lyrics=SAMPLE_LYRICS, llm_client=mock_llm)
        rec.answer_rag(self.SONGS, "rain night", top_k=5)
        mock_llm.answer_from_snippets.assert_called_once()
        _, snippets_arg = mock_llm.answer_from_snippets.call_args[0]
        assert isinstance(snippets_arg, list)
        assert all(isinstance(s, str) for s in snippets_arg)


# ─────────────────────────────────────────────────────────────
# GeminiClient
# ─────────────────────────────────────────────────────────────

class TestGeminiClient:

    def test_raises_without_api_key(self):
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
                GeminiClient()

    def test_returns_refusal_for_empty_snippets(self):
        with patch.dict("os.environ", {"GEMINI_API_KEY": "fake-key"}):
            with patch("src.llm_client.genai"):
                client = GeminiClient()
                result = client.answer_from_snippets("rain", [])
                assert isinstance(result, str)
                assert len(result) > 0

    def test_returns_one_explanation_per_snippet(self):
        with patch.dict("os.environ", {"GEMINI_API_KEY": "fake-key"}):
            with patch("src.llm_client.genai"):
                client = GeminiClient()
                mock_response = MagicMock()
                mock_response.text = "This song is about rain."
                client.model.generate_content.return_value = mock_response

                result = client.answer_from_snippets("rain", ["rain falls down", "ocean waves crash"])
                assert len(result) == 2
                assert client.model.generate_content.call_count == 2

    def test_explanation_is_stripped_string(self):
        with patch.dict("os.environ", {"GEMINI_API_KEY": "fake-key"}):
            with patch("src.llm_client.genai"):
                client = GeminiClient()
                mock_response = MagicMock()
                mock_response.text = "  Some explanation.  "
                client.model.generate_content.return_value = mock_response

                result = client.answer_from_snippets("rain", ["dark rainy night"])
                assert result[0] == "Some explanation."
