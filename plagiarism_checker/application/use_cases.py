from ..domain.entities import Document
from ..domain.similarity_service import CosineSimilarityService
from .dto import PlagiarismResult

DEFAULT_THRESHOLD = 70.0


class PlagiarismCheckUseCase:
    """
    Сценарий использования: проверка двух документов на плагиат.

    Принимает два объекта Document и порог схожести,
    делегирует вычисление доменному сервису CosineSimilarityService
    и возвращает DTO PlagiarismResult.
    """

    def execute(
        self,
        doc1: Document,
        doc2: Document,
        threshold: float = DEFAULT_THRESHOLD,
    ) -> PlagiarismResult:
        cosine_similarity_service = CosineSimilarityService()

        similarity = cosine_similarity_service.calculate(doc1, doc2)
        percentage = round(similarity * 100, 2)

        stats = cosine_similarity_service.word_stats(doc1, doc2)

        return PlagiarismResult(
            doc1_name=doc1.name,
            doc2_name=doc2.name,
            similarity_percentage=percentage,
            is_plagiarism=percentage >= threshold,
            doc1_word_count=stats["doc1_word_count"],
            doc2_word_count=stats["doc2_word_count"],
            common_unique_words=stats["common_unique_words"],
            total_unique_words=stats["total_unique_words"],
        )
