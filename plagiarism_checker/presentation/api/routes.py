from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from dishka.integrations.fastapi import DishkaRoute, FromDishka

from ...application.use_cases import PlagiarismCheckUseCase
from ...domain.entities import Document
from .schemas import PlagiarismResponse

router = APIRouter(route_class=DishkaRoute)


@router.post(
    "/check",
    response_model=PlagiarismResponse,
    summary="Проверить два документа на плагиат",
)
def check_plagiarism(
    use_case: FromDishka[PlagiarismCheckUseCase],
    file1: UploadFile = File(..., description="Первый текстовый документ (UTF-8)"),
    file2: UploadFile = File(..., description="Второй текстовый документ (UTF-8)"),
    threshold: float = Query(
        default=70.0,
        ge=0.0,
        le=100.0,
        description="Порог схожести (%), при превышении которого фиксируется плагиат",
    ),
) -> PlagiarismResponse:
    try:
        content1 = file1.file.read().decode("utf-8")
        content2 = file2.file.read().decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Оба файла должны быть текстовыми в кодировке UTF-8.")

    doc1 = Document(name=file1.filename or "документ1.txt", content=content1)
    doc2 = Document(name=file2.filename or "документ2.txt", content=content2)

    result = use_case.execute(doc1, doc2, threshold)

    return PlagiarismResponse(
        doc1_name=result.doc1_name,
        doc2_name=result.doc2_name,
        similarity_percentage=result.similarity_percentage,
        is_plagiarism=result.is_plagiarism,
        verdict="Плагиат обнаружен" if result.is_plagiarism else "Плагиат не обнаружен",
        doc1_word_count=result.doc1_word_count,
        doc2_word_count=result.doc2_word_count,
        common_unique_words=result.common_unique_words,
        total_unique_words=result.total_unique_words,
    )
