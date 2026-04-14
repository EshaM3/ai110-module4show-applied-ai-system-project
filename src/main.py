"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from src.recommender import load_songs, recommend_songs
from dotenv import load_dotenv
load_dotenv()

from src.lyric_recommender import LyricRecommender
from src.llm_client import GeminiClient


def try_create_llm_client():
    """
    Tries to create a GeminiClient.
    Returns (llm_client, has_llm: bool).
    """
    try:
        client = GeminiClient()
        return client, True
    except RuntimeError as exc:
        print("Warning: LLM features are disabled.")
        print(f"Reason: {exc}")
        return None, False

def run_rag(bot, has_llm, songs, top_k=5):
    """
    RAG to match songs based on lyrics and provide explanations.
    """
    if not has_llm or bot.llm_client is None:
        print("\nRAG for song lyrics is not available (no GEMINI_API_KEY).\n")
        return

    query = input("Enter a description of what you want your recommended songs' lyrics to be about:\n\n").strip()
    print(f"\nAnalyzing song lyrics...\n")


    print(f"Desired Song Description: {query}\n")
    return bot.answer_rag(songs, query, top_k)


def main() -> None:
    songs = load_songs("data/songs_new.csv")
    print(f"Loaded songs: {len(songs)}")

    option = None
    while option not in {"1", "2"}:
        option = input("\nEnter a number as a response to the following options...\n" \
        "(1): Enter User Profile preference data to be recommended songs based on certain metrics.\n" \
        "(2): Enter a description of what you want your recommended songs' lyrics to be about.\n")
        if option not in {"1", "2"}:
            print("Please enter a valid option number (1 or 2).")

    if option == "1":
        print("\nEnter your music preference profile:")

        while True:
            favorite_genre = input("  Favorite genre (e.g. rock, pop, hip-hop): ").strip().lower()
            if favorite_genre:
                break
            print("  Please enter a genre.")

        while True:
            try:
                target_energy = float(input("  Target energy (0.0 to 1.0): "))
                if 0.0 <= target_energy <= 1.0:
                    break
                print("  Please enter a value between 0.0 and 1.0.")
            except ValueError:
                print("  Please enter a number (e.g. 0.7).")

        while True:
            try:
                target_valence = float(input("  Target valence/positivity (0.0 to 1.0): "))
                if 0.0 <= target_valence <= 1.0:
                    break
                print("  Please enter a value between 0.0 and 1.0.")
            except ValueError:
                print("  Please enter a number (e.g. 0.5).")

        while True:
            try:
                target_tempo = float(input("  Target tempo in BPM (0.0 to 243.372): "))
                if 0.0 <= target_tempo <= 243.372:
                    break
                print("  Please enter a BPM value between 0.0 and 243.372.")
            except ValueError:
                print("  Please enter a number (e.g. 120).")

        while True:
            try:
                target_danceability = float(input("  Target danceability (0.0 to 1.0): "))
                if 0.0 <= target_danceability <= 1.0:
                    break
                print("  Please enter a value between 0.0 and 1.0.")
            except ValueError:
                print("  Please enter a number (e.g. 0.8).")

        while True:
            try:
                target_acoustic = float(input("  Target acousticness (0.0 to 1.0): "))
                if 0.0 <= target_acoustic <= 1.0:
                    break
                print("  Please enter a value between 0.0 and 1.0.")
            except ValueError:
                print("  Please enter a number (e.g. 0.3).")

        while True:
            no_explicit_input = input("  Exclude explicit songs? (true/false): ").strip().lower()
            if no_explicit_input == "true":
                no_explicit = True
                break
            elif no_explicit_input == "false":
                no_explicit = False
                break
            print("  Please enter true or false.")

        while True:
            only_instrumental_input = input("  Only instrumental songs? (true/false): ").strip().lower()
            if only_instrumental_input == "true":
                only_instrumental = True
                break
            elif only_instrumental_input == "false":
                only_instrumental = False
                break
            print("  Please enter true or false.")

        user_prefs = {
            "favorite_genre": favorite_genre,
            "target_energy": target_energy,
            "target_valence": target_valence,
            "target_tempo": target_tempo,
            "target_danceability": target_danceability,
            "target_acoustic": target_acoustic,
            "no_explicit": no_explicit,
            "only_instrumental": only_instrumental,
        }

        recommendations = recommend_songs(user_prefs, songs, k=5)

        divider = "-" * 50
        print(f"\n{'=' * 50}")
        print(f"  Top {len(recommendations)} Recommendations")
        print(f"{'=' * 50}")

        for i, rec in enumerate(recommendations, start=1):
            song, score, explanation = rec
            reasons = explanation.split("; ")

            print(f"\n  #{i}  {song['title']} - {song['artists']}")
            print(f"       Match Score: {score:.4f}")
            print(f"  {divider}")
            for reason in reasons:
                print(f"    * {reason}")

        print(f"\n{'=' * 50}\n")
    else:
        llm_client, has_llm = try_create_llm_client()
        bot = LyricRecommender(llm_client=llm_client, md_path="data/lyrics.md")

        matched_songs, scores, explanations = run_rag(bot, has_llm, songs, 5)

        if not matched_songs:
            print("\nSorry. We can't find a good enough song match for that.\n")
        else:
            divider = "-" * 50
            print(f"\n{'=' * 50}")
            print(f"  Top {len(matched_songs)} Recommendations")
            print(f"{'=' * 50}")

            for i, song in enumerate(matched_songs, start=1):
                score = scores[i - 1]
                explanation = explanations[i - 1]

                print(f"\n  #{i}  {song['title']} - {song['artists']}")
                print(f"       Match Score: {score}")
                print(f"  {divider}")
                print(f"    * {explanation}")

            print(f"\n{'=' * 50}\n")


if __name__ == "__main__":
    main()
