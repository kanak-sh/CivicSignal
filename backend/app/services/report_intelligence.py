import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DEFAULT_SIMILARITY_THRESHOLD = 0.40
DEFAULT_DISTANCE_THRESHOLD_METERS = 500

def preprocess_report_text(text: str) -> str:
    """Normalize citizen report text for similarity analysis."""

    if not text:
        return ""

    # Convert text to lowercase.
    text = text.lower()

    # Remove URLs.
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)

    # Replace punctuation and special characters with spaces.
    text = re.sub(r"[^\w\s]", " ", text)

    # Remove extra whitespace.
    text = re.sub(r"\s+", " ", text).strip()

    return text

def build_report_text(title: str, description: str | None = None) -> str:
    """Combine and preprocess a report's title and description."""

    combined_text = f"{title or ''} {description or ''}"

    return preprocess_report_text(combined_text)

def generate_tfidf_vectors(report_texts: list[str]):
    """Convert report texts into TF-IDF numerical vectors."""

    if not report_texts:
        return None, None

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
    )

    tfidf_matrix = vectorizer.fit_transform(report_texts)

    return vectorizer, tfidf_matrix

def calculate_report_similarity(tfidf_matrix):
    """Calculate pairwise cosine similarity between report vectors."""

    if tfidf_matrix is None or tfidf_matrix.shape[0] == 0:
        return None

    return cosine_similarity(tfidf_matrix)

def find_similar_report_pairs(
    similarity_matrix,
    threshold: float = 0.40,
):
    """Identify report pairs whose similarity meets the threshold."""

    if similarity_matrix is None:
        return []

    similar_pairs = []

    report_count = similarity_matrix.shape[0]

    for i in range(report_count):
        for j in range(i + 1, report_count):
            score = float(similarity_matrix[i, j])

            if score >= threshold:
                similar_pairs.append({
                    "report_index_1": i,
                    "report_index_2": j,
                    "similarity_score": round(score, 4),
                })

    return similar_pairs

from math import radians, sin, cos, sqrt, atan2


def calculate_geographic_distance(
    latitude_1: float,
    longitude_1: float,
    latitude_2: float,
    longitude_2: float,
) -> float:
    """Calculate the distance between two geographic coordinates in meters."""

    earth_radius = 6371000

    lat1 = radians(latitude_1)
    lat2 = radians(latitude_2)

    delta_lat = radians(latitude_2 - latitude_1)
    delta_lon = radians(longitude_2 - longitude_1)

    a = (
        sin(delta_lat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return earth_radius * c