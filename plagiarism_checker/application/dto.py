from dataclasses import dataclass


@dataclass
class PlagiarismResult:
    """Data Transfer Object содержащий результаты проверки на плагиат."""

    doc1_name: str
    doc2_name: str
    similarity_percentage: float
    is_plagiarism: bool
    doc1_word_count: int
    doc2_word_count: int
    common_unique_words: int
    total_unique_words: int
