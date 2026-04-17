"""
Доменный сервис для вычисления косинусной меры схожести текстов.

Теория
------
Каждый документ представляется вектором частот слов (TF-вектор).
Косинусная мера между двумя векторами A и B:

    cos(θ) = (A · B) / (‖A‖ · ‖B‖)

где:
    A · B  = Σ aᵢ · bᵢ           (скалярное произведение)
    ‖A‖    = √(Σ aᵢ²)            (евклидова норма)

Шаги:
    1. Токенизация: привести к нижнему регистру, выделить слова
       (латиница и кириллица).
    2. Подсчёт частот → TF-векторы.
    3. Объединить словари обоих документов.
    4. Применить формулу косинусного сходства.

Сторонние библиотеки (numpy, sklearn, scipy и др.) не используются.
"""

import math
import re
from collections import Counter
from typing import TypedDict

from .entities import Document

# Регулярное выражение: последовательность латинских или кириллических букв
_TOKEN_RE = re.compile(r"[a-zа-яё]+")


class WordStats(TypedDict):
    doc1_word_count: int
    doc2_word_count: int
    common_unique_words: int
    total_unique_words: int


class CosineSimilarityService:
    """
    Доменный сервис: вычисляет косинусную меру схожести двух документов
    на основе TF-векторов без использования сторонних библиотек.
    """

    def calculate(self, doc1: Document, doc2: Document) -> float:
        """Возвращает косинусную меру схожести в диапазоне [0.0, 1.0]."""
        freq1 = self._term_frequencies(doc1.content)
        freq2 = self._term_frequencies(doc2.content)
        return self._cosine(freq1, freq2)

    def word_stats(self, doc1: Document, doc2: Document) -> WordStats:
        """Возвращает статистику по словарному составу обоих документов."""
        tokens1 = self._tokenize(doc1.content)
        tokens2 = self._tokenize(doc2.content)

        set1 = set(tokens1)
        set2 = set(tokens2)

        return WordStats(
            doc1_word_count=len(tokens1),
            doc2_word_count=len(tokens2),
            common_unique_words=len(set1 & set2),
            total_unique_words=len(set1 | set2),
        )

    # ------------------------------------------------------------------
    # Вспомогательные методы
    # ------------------------------------------------------------------

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """Разбивает текст на токены (слова в нижнем регистре)."""
        return _TOKEN_RE.findall(text.lower())

    def _term_frequencies(self, text: str) -> Counter:
        """Возвращает счётчик частот слов для текста."""
        return Counter(self._tokenize(text))

    @staticmethod
    def _cosine(freq1: Counter, freq2: Counter) -> float:
        """
        Вычисляет косинусное сходство между двумя TF-векторами.

        Counter возвращает 0 для отсутствующих ключей, поэтому
        слова, встречающиеся только в одном документе, автоматически
        дают нулевой вклад в скалярное произведение.
        """
        if not freq1 or not freq2:
            return 0.0

        vocabulary = freq1.keys() | freq2.keys()

        dot_product: float = sum(freq1[w] * freq2[w] for w in vocabulary)
        norm1: float = math.sqrt(sum(v * v for v in freq1.values()))
        norm2: float = math.sqrt(sum(v * v for v in freq2.values()))

        if norm1 == 0.0 or norm2 == 0.0:
            return 0.0

        return dot_product / (norm1 * norm2)
