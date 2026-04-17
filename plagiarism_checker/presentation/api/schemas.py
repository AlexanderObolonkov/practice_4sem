from pydantic import BaseModel, Field


class PlagiarismResponse(BaseModel):
    doc1_name: str
    doc2_name: str
    similarity_percentage: float = Field(description="Косинусная мера схожести в процентах [0–100]")
    is_plagiarism: bool = Field(description="True, если схожесть >= порога")
    verdict: str
    doc1_word_count: int
    doc2_word_count: int
    common_unique_words: int
    total_unique_words: int
