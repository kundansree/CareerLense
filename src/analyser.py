
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.jd_parser import get_relevant_job_text


def analyze_skills(resume_skills, job_skills):

    resume_set = set(resume_skills)
    job_set = set(job_skills)

    matched_skills = resume_set.intersection(job_set)
    missing_skills = job_set - resume_set

    if len(job_set) > 0:
        match_score = (
            len(matched_skills) / len(job_set)
        ) * 100
    else:
        match_score = 0

    return matched_skills, missing_skills, match_score


def calculate_text_similarity(
    resume_text,
    job_description
):
    """
    Calculate TF-IDF cosine similarity using
    relevant job description content.
    """

    if not isinstance(resume_text, str):
        return 0.0

    if not isinstance(job_description, str):
        return 0.0

    relevant_job_text = get_relevant_job_text(
        job_description
    )

    if not resume_text.strip():
        return 0.0

    if not relevant_job_text.strip():
        return 0.0

    documents = [
        resume_text,
        relevant_job_text
    ]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True
    )

    try:

        tfidf_matrix = vectorizer.fit_transform(
            documents
        )

        similarity = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:2]
        )

        return float(similarity[0][0])

    except ValueError:

        return 0.0
