import csv
from typing import List, Dict, Tuple

def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file.
    Required by src/main.py
    """
    print(f"Loading songs from {csv_path}...")
    songs: List[Dict] = []

    with open(csv_path, newline='', encoding='utf-8') as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            if not row:
                continue

            songs.append({
                'id': int(row['id']),
                'title': row['title'],
                'artists': row['artists'],
                'genre': row['genre'],
                # 'mood': row['mood'],
                'energy': float(row['energy']),
                'tempo_bpm': float(row['tempo_bpm']),
                'valence': float(row['valence']),
                'danceability': float(row['danceability']),
                'acousticness': float(row['acousticness']),
                'instrumentalness': float(row['instrumentalness']),
                'explicit': bool(row['explicit'])
            })

    return songs

MIN_TEMPO = 0.0
MAX_TEMPO = 243.372
TEMPO_RANGE = MAX_TEMPO - MIN_TEMPO

RELATED_GENRES = {
    "acoustic": {"folk", "singer-songwriter", "country", "guitar", "indie"},
    "afrobeat": {"world-music", "funk", "soul", "dance"},
    "alt-rock": {"rock", "alternative", "grunge", "indie", "punk-rock"},
    "alternative": {"rock", "indie", "alt-rock", "grunge", "emo"},
    "ambient": {"electronic", "chill", "new-age", "sleep", "study"},
    "anime": {"j-pop", "j-rock", "pop"},
    "black-metal": {"metal", "death-metal", "goth", "heavy-metal"},
    "bluegrass": {"country", "folk", "acoustic"},
    "blues": {"jazz", "soul", "r-n-b", "rock"},
    "brazil": {"latin", "samba", "mpb", "pagode", "forro"},
    "breakbeat": {"electronic", "dance", "hip-hop", "edm"},
    "british": {"rock", "pop", "indie", "alternative"},
    "cantopop": {"pop", "k-pop", "mandopop", "j-pop"},
    "chicago-house": {"house", "electronic", "dance", "club"},
    "children": {"kids", "disney", "happy"},
    "chill": {"ambient", "lofi", "new-age", "study", "sleep"},
    "classical": {"ambient", "opera", "piano", "new-age"},
    "club": {"dance", "electronic", "house", "edm", "party"},
    "comedy": {"pop", "show-tunes"},
    "country": {"folk", "acoustic", "bluegrass", "honky-tonk", "singer-songwriter"},
    "dance": {"pop", "electronic", "edm", "house", "club", "party"},
    "dancehall": {"reggae", "dub", "ska", "dance"},
    "death-metal": {"metal", "black-metal", "grindcore", "heavy-metal"},
    "deep-house": {"house", "electronic", "progressive-house", "chicago-house"},
    "detroit-techno": {"techno", "electronic", "edm", "minimal-techno"},
    "disco": {"funk", "dance", "soul", "pop", "groove"},
    "disney": {"children", "kids", "pop", "show-tunes"},
    "drum-and-bass": {"electronic", "breakbeat", "dubstep", "edm"},
    "dub": {"reggae", "dancehall", "electronic"},
    "dubstep": {"electronic", "edm", "drum-and-bass"},
    "edm": {"electronic", "dance", "house", "techno", "dubstep", "trance"},
    "electro": {"electronic", "dance", "hip-hop", "edm"},
    "electronic": {"synth-pop", "pop", "dance", "edm", "techno", "house", "club"},
    "emo": {"punk", "rock", "alternative", "hardcore", "punk-rock"},
    "folk": {"country", "acoustic", "indie", "singer-songwriter", "bluegrass"},
    "forro": {"latin", "brazil", "samba"},
    "french": {"pop", "electronic", "indie"},
    "funk": {"soul", "r-n-b", "disco", "groove", "hip-hop"},
    "garage": {"rock", "punk", "alternative"},
    "german": {"electronic", "techno", "pop"},
    "gospel": {"soul", "r-n-b", "blues"},
    "goth": {"rock", "alternative", "industrial", "black-metal"},
    "grindcore": {"metal", "hardcore", "death-metal", "heavy-metal"},
    "groove": {"funk", "soul", "disco", "r-n-b"},
    "grunge": {"rock", "alt-rock", "alternative", "punk"},
    "guitar": {"acoustic", "folk", "rock", "blues"},
    "happy": {"pop", "dance", "children", "party"},
    "hard-rock": {"rock", "metal", "punk", "alternative"},
    "hardcore": {"punk", "metal", "emo", "grindcore"},
    "hardstyle": {"edm", "electronic", "techno", "dance"},
    "heavy-metal": {"metal", "hard-rock", "death-metal", "black-metal"},
    "hip-hop": {"r-n-b", "funk", "soul", "trip-hop"},
    "honky-tonk": {"country", "bluegrass", "folk"},
    "house": {"electronic", "dance", "edm", "deep-house", "club"},
    "idm": {"electronic", "ambient", "techno"},
    "indian": {"world-music", "classical"},
    "indie": {"alternative", "rock", "indie-pop", "folk"},
    "indie-pop": {"pop", "indie", "alternative", "power-pop"},
    "industrial": {"electronic", "metal", "goth", "alternative"},
    "iranian": {"world-music", "pop"},
    "j-dance": {"j-pop", "dance", "electronic"},
    "j-idol": {"j-pop", "pop"},
    "j-pop": {"k-pop", "pop", "anime", "j-rock", "j-dance"},
    "j-rock": {"rock", "alternative", "anime", "j-pop"},
    "jazz": {"blues", "soul", "funk", "piano"},
    "k-pop": {"pop", "j-pop", "dance", "electronic"},
    "kids": {"children", "disney", "happy"},
    "latin": {"pop", "reggae", "world-music", "reggaeton", "salsa", "samba", "latino"},
    "latino": {"latin", "reggaeton", "salsa", "pop"},
    "lofi": {"ambient", "chill", "jazz", "study"},
    "malay": {"pop", "world-music"},
    "mandopop": {"pop", "cantopop", "k-pop"},
    "metal": {"rock", "punk", "alternative", "heavy-metal", "hard-rock"},
    "metalcore": {"metal", "hardcore", "heavy-metal", "emo"},
    "minimal-techno": {"techno", "electronic", "detroit-techno"},
    "mpb": {"brazil", "samba", "latin"},
    "new-age": {"ambient", "classical", "chill", "sleep", "study"},
    "opera": {"classical", "show-tunes"},
    "pagode": {"brazil", "samba", "mpb"},
    "party": {"dance", "pop", "edm", "club"},
    "piano": {"classical", "jazz", "acoustic"},
    "pop": {"indie-pop", "synth-pop", "electronic", "latin", "dance", "k-pop"},
    "pop-film": {"pop", "show-tunes", "disney"},
    "power-pop": {"pop", "indie-pop", "rock"},
    "progressive-house": {"house", "electronic", "edm", "deep-house"},
    "psych-rock": {"rock", "alternative", "indie"},
    "punk": {"rock", "hardcore", "emo", "alternative"},
    "punk-rock": {"punk", "rock", "alternative", "emo"},
    "r-n-b": {"soul", "hip-hop", "funk", "blues"},
    "reggae": {"ska", "latin", "folk", "dub", "dancehall"},
    "reggaeton": {"latin", "reggae", "dance", "latino"},
    "rock": {"indie", "alternative", "metal", "punk", "alt-rock", "hard-rock"},
    "rock-n-roll": {"rock", "blues", "country", "rockabilly"},
    "rockabilly": {"rock-n-roll", "country", "folk"},
    "romance": {"pop", "soul", "acoustic", "singer-songwriter"},
    "sad": {"acoustic", "singer-songwriter", "indie", "ambient"},
    "salsa": {"latin", "latino", "dance"},
    "samba": {"brazil", "latin", "pagode", "mpb"},
    "sertanejo": {"brazil", "country", "latin"},
    "show-tunes": {"pop", "pop-film", "disney", "opera"},
    "singer-songwriter": {"folk", "acoustic", "indie", "country"},
    "ska": {"reggae", "punk", "dancehall"},
    "sleep": {"ambient", "new-age", "chill", "study"},
    "songwriter": {"singer-songwriter", "folk", "acoustic", "indie"},
    "soul": {"r-n-b", "funk", "blues", "jazz", "gospel"},
    "spanish": {"latin", "world-music"},
    "study": {"ambient", "chill", "classical", "new-age", "sleep"},
    "swedish": {"pop", "electronic", "indie"},
    "synth-pop": {"electronic", "pop", "ambient", "dance"},
    "tango": {"latin", "world-music"},
    "techno": {"electronic", "edm", "minimal-techno", "detroit-techno"},
    "trance": {"electronic", "edm", "house", "ambient"},
    "trip-hop": {"electronic", "hip-hop", "ambient", "chill"},
    "turkish": {"world-music", "pop"},
    "world-music": {"latin", "folk", "afrobeat", "reggae", "indian"},
}

WEIGHTS = {
    "genre": 0.35,
    "energy": 0.25,
    "valence": 0.18,
    "dance": 0.10,
    "acoustic": 0.08,
    "tempo_bpm": 0.04
}


def _get_first_value(source, *keys):
    """Return the first matching value from a dict or object by trying each key in order."""
    for key in keys:
        if isinstance(source, dict) and key in source:
            return source[key]
        if not isinstance(source, dict) and hasattr(source, key):
            return getattr(source, key)
    return None


def _to_float(value, default: float = 0.0) -> float:
    """Safely convert a value to float, returning default if conversion fails."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _match_score(value, target, related_map):
    """Return a (score, reason) tuple for exact, related, or no match against a target value."""
    if value == target:
        return 1.0, "exact match"
    if target in related_map and value in related_map[target]:
        return 0.5, "related match"
    return 0.0, "no match"


def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Score a song against a user preference profile and return reasons."""
    user_genre = _get_first_value(user_prefs, "genre", "favorite_genre")
    user_energy = _to_float(_get_first_value(user_prefs, "energy", "target_energy"))
    user_valence = _to_float(_get_first_value(user_prefs, "valence", "target_valence"))
    user_tempo = max(MIN_TEMPO, min(MAX_TEMPO, _to_float(_get_first_value(user_prefs, "tempo", "target_tempo"))))
    user_dance = _to_float(_get_first_value(user_prefs, "dance", "target_dance", "target_danceability"))
    user_acoustic = _to_float(_get_first_value(user_prefs, "acoustic", "target_acoustic"))

    song_genre = _get_first_value(song, "genre")
    song_energy = _to_float(_get_first_value(song, "energy"))
    song_valence = _to_float(_get_first_value(song, "valence"))
    song_tempo = _to_float(_get_first_value(song, "tempo_bpm"))
    song_dance = _to_float(_get_first_value(song, "danceability"))
    song_acoustic = _to_float(_get_first_value(song, "acousticness"))

    reasons: List[str] = []
    total_score = 0.0

    genre_score, genre_reason = _match_score(song_genre, user_genre, RELATED_GENRES)
    genre_contribution = genre_score * WEIGHTS["genre"]
    total_score += genre_contribution
    reasons.append(f"genre {genre_reason} (+{genre_contribution:.2f})")

    energy_score = max(0.0, 1.0 - abs(song_energy - user_energy))
    energy_contribution = energy_score * WEIGHTS["energy"]
    total_score += energy_contribution
    reasons.append(f"energy closeness (+{energy_contribution:.2f})")

    valence_score = max(0.0, 1.0 - abs(song_valence - user_valence))
    valence_contribution = valence_score * WEIGHTS["valence"]
    total_score += valence_contribution
    reasons.append(f"valence closeness (+{valence_contribution:.2f})")

    tempo_score = max(0.0, 1.0 - abs(song_tempo - user_tempo) / TEMPO_RANGE)
    tempo_contribution = tempo_score * WEIGHTS["tempo_bpm"]
    total_score += tempo_contribution
    reasons.append(f"tempo closeness (+{tempo_contribution:.2f})")

    dance_score = max(0.0, 1.0 - abs(song_dance - user_dance))
    dance_contribution = dance_score * WEIGHTS["dance"]
    total_score += dance_contribution
    reasons.append(f"danceability closeness (+{dance_contribution:.2f})")

    acoustic_score = max(0.0, 1.0 - abs(song_acoustic - user_acoustic))
    acoustic_contribution = acoustic_score * WEIGHTS["acoustic"]
    total_score += acoustic_contribution
    reasons.append(f"acousticness closeness (+{acoustic_contribution:.2f})")

    return round(total_score, 4), reasons


def _novelty_distance(user_prefs: Dict, song: Dict) -> float:
    """Compute a novelty distance score measuring how different a song is from the user's preferences."""
    song_genre = _get_first_value(song, "genre")
    song_energy = _to_float(_get_first_value(song, "energy"))
    song_valence = _to_float(_get_first_value(song, "valence"))
    song_tempo = _to_float(_get_first_value(song, "tempo_bpm"))
    song_dance = _to_float(_get_first_value(song, "danceability"))
    song_acoustic = _to_float(_get_first_value(song, "acousticness"))

    user_genre = _get_first_value(user_prefs, "genre", "favorite_genre")
    target_energy = _to_float(_get_first_value(user_prefs, "energy", "target_energy"))
    target_valence = _to_float(_get_first_value(user_prefs, "valence", "target_valence"))
    target_tempo = max(MIN_TEMPO, min(MAX_TEMPO, _to_float(_get_first_value(user_prefs, "tempo", "target_tempo"))))
    target_dance = _to_float(_get_first_value(user_prefs, "dance", "target_dance", "target_danceability"))
    target_acoustic = _to_float(_get_first_value(user_prefs, "acoustic", "target_acoustic"))

    genre_distance = 0.0 if song_genre == user_genre else 1.0
    tempo_distance = abs(song_tempo - target_tempo) / TEMPO_RANGE

    return (
        genre_distance
        + abs(song_energy - target_energy)
        + abs(song_valence - target_valence)
        + tempo_distance
        + abs(song_dance - target_dance)
        + abs(song_acoustic - target_acoustic)
    )


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """
    Functional implementation of the recommendation logic.
    Required by src/main.py
    """
    user_no_explicit = _get_first_value(user_prefs, "no_explicit")
    user_only_instrumental = _get_first_value(user_prefs, "only_instrumental")
    if user_no_explicit is True:
        songs = [s for s in songs if not _get_first_value(s, "explicit")]
    if user_only_instrumental is True:
        songs = [s for s in songs if (_to_float(_get_first_value(s, "instrumentalness")) >= 0.89)]

    unique_songs: List[Dict] = []
    seen_keys = set()

    for song in songs:
        unique_key = (song.get("title"), song.get("artists"))
        if unique_key in seen_keys:
            continue
        seen_keys.add(unique_key)
        unique_songs.append(song)

    scored_songs = []
    for song in unique_songs:
        score, reasons = score_song(user_prefs, song)
        explanation = "; ".join(reasons)
        novelty = _novelty_distance(user_prefs, song)
        scored_songs.append((song, score, novelty, explanation))

    scored_songs.sort(key=lambda item: (item[1], item[2]), reverse=True)

    return [(song, score, explanation) for song, score, _, explanation in scored_songs[:k]]