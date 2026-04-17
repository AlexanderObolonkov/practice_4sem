"""
Точка входа REST API системы проверки плагиата.

Запуск:
    uvicorn main:app --reload

Интерактивная документация:
    http://localhost:8000/docs
"""

from fastapi import FastAPI
from dishka.integrations.fastapi import setup_dishka

from plagiarism_checker.container import create_container
from plagiarism_checker.presentation.api.routes import router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Проверка плагиата",
        description=(
            "Определяет схожесть текстовых документов с помощью косинусной меры "
            "на основе TF-векторов.\n\n"
            "Загрузите два текстовых файла и получите процент совпадения."
        ),
        version="1.0.0",
    )

    container = create_container()
    setup_dishka(container, app=app)

    app.include_router(router, prefix="/api/v1", tags=["плагиат"])

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
