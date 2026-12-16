from dataclasses import dataclass
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from faq_store import FAQ_ITEMS, clean_text


@dataclass
class MatchResult:
    answer: str
    matched_question: str | None
    topic: str
    score: float
    is_fallback: bool


class FaqMatcher:
    def __init__(self, faqs: list[dict[str, str]] = FAQ_ITEMS, min_score: float = 0.22):
        self.faqs = faqs
        self.min_score = min_score
        # Word + bigram TF-IDF catches short multi-word phrases like "gel pack" or "shelf life".
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        corpus = [clean_text(f"{item['question']} {item['topic']}") for item in self.faqs]
        self.matrix = self.vectorizer.fit_transform(corpus)

    def ask(self, user_query: str) -> MatchResult:
        cleaned_query = clean_text(user_query)
        if not cleaned_query:
            return MatchResult(
                answer="Ask a question about gel packs, packouts, loggers, excursions, or shelf life.",
                matched_question=None,
                topic="Prompt",
                score=0.0,
                is_fallback=True,
            )

        query_vec = self.vectorizer.transform([cleaned_query])
        scores: np.ndarray = cosine_similarity(query_vec, self.matrix).flatten()
        best_idx = int(np.argmax(scores))
        best_score = float(scores[best_idx])

        # Threshold prevents unrelated queries from getting a confident-looking wrong answer.
        if best_score < self.min_score:
            sample_topics = ", ".join(sorted({item["topic"] for item in self.faqs[:5]}))
            return MatchResult(
                answer=(
                    "I didn't find a close match for that. Try rephrasing or ask about: "
                    f"{sample_topics}."
                ),
                matched_question=None,
                topic="Fallback",
                score=best_score,
                is_fallback=True,
            )

        selected = self.faqs[best_idx]
        return MatchResult(
            answer=selected["answer"],
            matched_question=selected["question"],
            topic=selected["topic"],
            score=best_score,
            is_fallback=False,
        )