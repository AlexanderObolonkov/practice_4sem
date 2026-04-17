"""
CLI-интерфейс системы проверки плагиата.

Использование:
    python cli.py <файл1> <файл2> [--threshold ПРОЦЕНТ]

Пример:
    python cli.py sample_files/doc1.txt sample_files/doc2.txt --threshold 60
"""

import sys
from pathlib import Path


def main() -> None:
    # Разбор аргументов командной строки (только stdlib)
    args = sys.argv[1:]
    if len(args) < 2:
        print("Использование: python cli.py <файл1> <файл2> [--threshold ПРОЦЕНТ]")
        sys.exit(1)

    file1_path = Path(args[0])
    file2_path = Path(args[1])
    threshold = 70.0

    if "--threshold" in args:
        idx = args.index("--threshold")
        try:
            threshold = float(args[idx + 1])
        except (IndexError, ValueError):
            print("Ошибка: параметр --threshold требует числового значения.")
            sys.exit(1)
        if not (0.0 <= threshold <= 100.0):
            print("Ошибка: --threshold должен быть в диапазоне от 0 до 100.")
            sys.exit(1)

    # Проверка существования файлов
    for path in (file1_path, file2_path):
        if not path.exists():
            print(f"Ошибка: файл не найден — {path}")
            sys.exit(1)

    # Основная логика (напрямую через domain/application, без FastAPI)
    from plagiarism_checker.domain.entities import Document
    from plagiarism_checker.application.use_cases import PlagiarismCheckUseCase

    doc1 = Document(name=file1_path.name, content=file1_path.read_text(encoding="utf-8"))
    doc2 = Document(name=file2_path.name, content=file2_path.read_text(encoding="utf-8"))

    result = PlagiarismCheckUseCase().execute(doc1, doc2, threshold)

    # Вывод результатов
    sep = "=" * 48
    verdict = "ПЛАГИАТ ОБНАРУЖЕН" if result.is_plagiarism else "Плагиат не обнаружен"
    print(f"\n{sep}")
    print(f"  Отчёт о проверке на плагиат")
    print(sep)
    print(f"  Документ 1             : {result.doc1_name}")
    print(f"  Документ 2             : {result.doc2_name}")
    print(sep)
    print(f"  Слов в документе 1     : {result.doc1_word_count}")
    print(f"  Слов в документе 2     : {result.doc2_word_count}")
    print(f"  Общих уникальных слов  : {result.common_unique_words}")
    print(f"  Всего уникальных слов  : {result.total_unique_words}")
    print(sep)
    print(f"  Косинусная схожесть    : {result.similarity_percentage:.2f}%")
    print(f"  Порог                  : {threshold:.1f}%")
    print(f"  Вердикт                : {verdict}")
    print(f"{sep}\n")


if __name__ == "__main__":
    main()
