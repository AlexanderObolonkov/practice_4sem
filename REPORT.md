# ОТЧЁТ ПО УЧЕБНОЙ ПРАКТИКЕ

*(Титульный лист — оформляется по шаблону ГУАП)*

---

## СОДЕРЖАНИЕ

1. Введение
2. Основная часть
    - 2.1. Анализ задачи и методов решения
    - 2.2. Проектирование программного решения
    - 2.3. Реализация
    - 2.4. Тестирование и отладка
    - 2.5. Результаты работы
3. Заключение
4. Список использованных источников
5. Приложения

---

## 1. ВВЕДЕНИЕ

### Актуальность

Проблема академической нечестности является одной из ключевых в современной системе образования и научной деятельности.
По данным исследований, значительная доля студенческих работ содержит заимствования без корректного указания источников.
Ручная проверка текстов на плагиат трудоёмка и субъективна, что делает разработку автоматизированных инструментов
выявления текстовых заимствований актуальной задачей в области программной инженерии.

Для специалиста по направлению 09.03.04 «Программная инженерия» умение проектировать и реализовывать системы обработки
текстовых данных — важная профессиональная компетенция. Разработка подобного инструмента объединяет задачи
проектирования архитектуры программного обеспечения, реализации алгоритмов обработки естественного языка и построения
программных интерфейсов.

### Цель практики

Разработать программу проверки двух текстовых документов на плагиат на основе косинусной меры схожести с использованием
архитектурных принципов Clean Architecture.

### Задачи

Для достижения поставленной цели были решены следующие задачи:

1. Изучить и проанализировать существующие методы определения схожести текстовых документов.
2. Обосновать выбор алгоритма и технологического стека.
3. Спроектировать архитектуру программного решения на основе Clean Architecture.
4. Реализовать алгоритм вычисления косинусной меры без использования сторонних ML-библиотек.
5. Разработать два интерфейса взаимодействия: командную строку (CLI) и REST API.
6. Провести тестирование и устранить выявленные ошибки.

### Краткий обзор технологий

| Технология  | Назначение                               |
|-------------|------------------------------------------|
| Python 3.11 | Язык реализации                          |
| FastAPI     | Веб-фреймворк для REST API               |
| dishka      | IoC-контейнер для внедрения зависимостей |
| Pydantic    | Валидация данных и схемы ответов API     |
| Poetry      | Управление зависимостями и сборкой       |

---

## 2. ОСНОВНАЯ ЧАСТЬ

### 2.1. Анализ задачи и методов решения

#### Формулировка задачи

Требуется разработать программу, которая принимает на вход два текстовых файла, вычисляет степень их лексического
сходства и выводит процент совпадения с вердиктом о наличии или отсутствии плагиата. Порог принятия решения задаётся
пользователем.

#### Обзор методов определения схожести текстов

В задачах обнаружения плагиата применяется ряд устоявшихся подходов [1]:

**Метод отпечатков (fingerprinting / shingling).** Документ разбивается на перекрывающиеся последовательности слов
фиксированной длины (shingles). Для каждого shingle вычисляется хеш, образуя множество «отпечатков» документа.
Схожесть двух документов оценивается по мере Жаккара:

```
J(A, B) = |A ∩ B| / |A ∪ B|
```

Для эффективного вычисления меры Жаккара на больших коллекциях применяется алгоритм MinHash, позволяющий
аппроксимировать
её через минимальные хеши случайных перестановок. Метод устойчив к перестановке предложений и добавлению незначительных
вставок, однако требует подбора длины shingle: слишком короткие фрагменты увеличивают шум, слишком длинные — снижают
чувствительность. Вычислительная сложность при точном подсчёте — O(n·k), где n — размер документа, k — количество
shingles.

**Метод n-грамм.** Документ разбивается на все возможные последовательности из n слов подряд (биграммы при n=2,
триграммы при n=3 и т.д.). Схожесть определяется долей общих n-грамм:

```
sim = 2 · |ngrams(A) ∩ ngrams(B)| / (|ngrams(A)| + |ngrams(B)|)
```

Это формула Дайса (Dice coefficient), широко применяемая в задачах сравнения строк. Метод хорошо выявляет дословные и
близкие к дословным заимствования, однако чувствителен к перефразированию и синонимической замене. С увеличением n
точность обнаружения заимствований растёт, но одновременно снижается отзыв.

**Расстояние Левенштейна (редакционное расстояние).** Вычисляется минимальное количество операций вставки, удаления и
замены символов, необходимых для преобразования одной строки в другую. Нормированная версия используется как мера
схожести: sim = 1 - edit_distance(A, B) / max(len(A), len(B)). Метод применяется преимущественно для сравнения коротких
текстов или фрагментов, так как алгоритм динамического программирования имеет квадратичную сложность O(m·n) по длине
строк.

**Векторная модель пространства (VSM) с косинусной мерой.** Каждый документ представляется вектором числовых весов
слов в пространстве размерности |V|, где V — общий словарь коллекции. В качестве весов используются:

- **TF (Term Frequency)** — абсолютная или нормированная частота слова в документе.
- **TF-IDF** — частота слова, взвешенная обратной документной частотой: IDF(t) = log(N / df(t)), где N — количество
  документов, df(t) — количество документов, содержащих слово t. Слова, редко встречающиеся в коллекции, получают
  больший вес, что снижает влияние стоп-слов.

Схожесть двух векторов A и B определяется через косинус угла между ними:

```
cos(θ) = (A · B) / (‖A‖ · ‖B‖)
```

Результат не зависит от длины документов, что делает метод устойчивым к разнице в объёме текстов. Метод прост в
реализации, интерпретируем и эффективно работает для задач лексического сравнения [2].

**Нейросетевые методы (BERT, sentence-transformers).** Современные языковые модели формируют для каждого текста
плотный вектор-эмбеддинг в пространстве высокой размерности (768 и более), кодирующий семантику предложения в контексте.
Схожесть вычисляется как косинусная близость эмбеддингов. Методы семейства BERT (RoBERTa, DeBERTa, multilingual BERT)
обнаруживают смысловой плагиат даже при полном перефразировании и замене всех слов синонимами. Основные недостатки:
необходимость загрузки предобученной модели (от нескольких сотен МБ до нескольких ГБ), зависимость от специализированных
библиотек (transformers, sentence-transformers) и значительные вычислительные ресурсы при инференсе без GPU.

**Сравнительная таблица методов:**

| Метод                        | Устойчивость к перефразированию | Сложность реализации | Вычислительная сложность |
|------------------------------|---------------------------------|----------------------|--------------------------|
| Fingerprinting (MinHash)     | Средняя                         | Средняя              | O(n·k)                   |
| N-граммы (Dice)              | Низкая                          | Низкая               | O(n)                     |
| Редакционное расстояние      | Низкая                          | Низкая               | O(m·n)                   |
| VSM + косинусная мера        | Низкая                          | Низкая               | O(n)                     |
| BERT / sentence-transformers | Высокая                         | Высокая              | O(n), GPU                |

#### Обоснование выбора метода

Для данной задачи выбрана **косинусная мера на основе TF-векторов** по следующим причинам:

- Не требует сторонних ML-библиотек, что соответствует условиям задания.
- Алгоритм прозрачен и допускает полную самостоятельную реализацию.
- Достаточная точность для выявления лексических заимствований, типичных для студенческих работ.
- Линейная вычислительная сложность по размеру словаря.

---

### 2.2. Проектирование программного решения

#### Архитектура

Программа спроектирована в соответствии с принципами **Clean Architecture** [3] — подхода, при котором код организован в
концентрические слои с направленностью зависимостей строго от внешних слоёв к внутренним. Это обеспечивает независимость
бизнес-логики от фреймворков и интерфейсов.

Структура проекта:

```
plagiarism_checker/
├── domain/
│   ├── entities.py           # Сущность Document
│   └── similarity_service.py # Доменный сервис
├── application/
│   ├── dto.py                # PlagiarismResult (DTO)
│   └── use_cases.py          # PlagiarismCheckUseCase
├── presentation/
│   └── api/
│       ├── routes.py         # FastAPI-эндпоинт
│       └── schemas.py        # Pydantic-схемы
└── container.py              # DI-контейнер (dishka)
```

**Слой Domain** содержит основные бизнес-сущности и доменный сервис, независимые от любых внешних технологий.

**Слой Application** реализует сценарии использования (use cases) — оркестрацию доменных объектов для выполнения
бизнес-операций.

**Слой Presentation** отвечает за взаимодействие с пользователем: обрабатывает HTTP-запросы, валидирует входные данные,
формирует ответы.

#### Схема взаимодействия компонентов

```
HTTP-запрос / CLI
       │
       ▼
 ┌─────────────┐
 │ Presentation│  routes.py — принимает файлы, вызывает use case
 └──────┬──────┘
        │
        ▼
 ┌─────────────┐
 │ Application │  PlagiarismCheckUseCase.execute()
 └──────┬──────┘
        │
        ▼
 ┌─────────────┐
 │   Domain    │  CosineSimilarityService.calculate()
 │             │  CosineSimilarityService.word_stats()
 └─────────────┘
```

#### Диаграмма классов

*Рис. 1. Диаграмма классов*

```mermaid
classDiagram
    direction TB

    namespace Domain {
        class Document {
            +name: str
            +content: str
        }
        class WordStats {
            <<TypedDict>>
            +doc1_word_count: int
            +doc2_word_count: int
            +common_unique_words: int
            +total_unique_words: int
        }
        class CosineSimilarityService {
            +calculate(doc1, doc2) float
            +word_stats(doc1, doc2) WordStats
            -_tokenize(text) list[str]
            -_term_frequencies(text) Counter
            -_cosine(freq1, freq2) float
        }
    }

    namespace Application {
        class PlagiarismResult {
            <<dataclass>>
            +doc1_name: str
            +doc2_name: str
            +similarity_percentage: float
            +is_plagiarism: bool
            +doc1_word_count: int
            +doc2_word_count: int
            +common_unique_words: int
            +total_unique_words: int
        }
        class PlagiarismCheckUseCase {
            +execute(doc1, doc2, threshold) PlagiarismResult
        }
    }

    namespace Presentation {
        class PlagiarismResponse {
            <<Pydantic BaseModel>>
            +doc1_name: str
            +doc2_name: str
            +similarity_percentage: float
            +is_plagiarism: bool
            +verdict: str
            +doc1_word_count: int
            +doc2_word_count: int
            +common_unique_words: int
            +total_unique_words: int
        }
        class AppProvider {
            <<dishka Provider>>
            +plagiarism_check_use_case: Scope.REQUEST
        }
    }

    CosineSimilarityService ..> Document : использует
    CosineSimilarityService ..> WordStats : возвращает
    PlagiarismCheckUseCase ..> Document : принимает
    PlagiarismCheckUseCase ..> CosineSimilarityService : создаёт
    PlagiarismCheckUseCase ..> PlagiarismResult : возвращает
    AppProvider ..> PlagiarismCheckUseCase : предоставляет
    PlagiarismResponse ..> PlagiarismResult : строится из
```

#### Алгоритм вычисления косинусной меры

*Рис. 1. Блок-схема алгоритма косинусной меры* *(ПЛЕЙСХОЛДЕР — скриншот/изображение блок-схемы)*

Словесное описание шагов:

1. **Токенизация.** Текст приводится к нижнему регистру. Регулярным выражением `[a-zа-яё]+` извлекаются
   последовательности латинских и кириллических букв. Знаки препинания и числа отбрасываются.

2. **Подсчёт частот (TF-вектор).** Для каждого документа строится словарь `{слово: количество_вхождений}`.

3. **Объединение словарей.** Формируется общее множество всех уникальных слов из обоих документов.

4. **Вычисление скалярного произведения.** Для каждого слова из общего словаря произведение его частот в первом и втором
   документе прибавляется к сумме. Слова, отсутствующие в одном из документов, дают нулевой вклад.

5. **Вычисление норм.** Для каждого документа вычисляется евклидова норма TF-вектора.

6. **Косинусная мера.** Скалярное произведение делится на произведение норм. Результат — число в диапазоне [0; 1],
   умножается на 100 для получения процентов.

#### Описание структур данных

**Document** — доменная сущность, описывающая анализируемый документ:

| Поле      | Тип   | Описание             |
|-----------|-------|----------------------|
| `name`    | `str` | Имя файла            |
| `content` | `str` | Текстовое содержимое |

**PlagiarismResult** — DTO (Data Transfer Object) с результатами проверки, передаваемый из слоя Application в слой
Presentation:

| Поле                    | Тип     | Описание                         |
|-------------------------|---------|----------------------------------|
| `doc1_name`             | `str`   | Имя первого документа            |
| `doc2_name`             | `str`   | Имя второго документа            |
| `similarity_percentage` | `float` | Процент схожести [0.0–100.0]     |
| `is_plagiarism`         | `bool`  | Превышен ли порог                |
| `doc1_word_count`       | `int`   | Количество слов в документе 1    |
| `doc2_word_count`       | `int`   | Количество слов в документе 2    |
| `common_unique_words`   | `int`   | Количество общих уникальных слов |
| `total_unique_words`    | `int`   | Размер объединённого словаря     |

**WordStats** — TypedDict со статистикой словарного состава, возвращаемый доменным сервисом:

| Поле                  | Тип   | Описание                               |
|-----------------------|-------|----------------------------------------|
| `doc1_word_count`     | `int` | Общее количество токенов в документе 1 |
| `doc2_word_count`     | `int` | Общее количество токенов в документе 2 |
| `common_unique_words` | `int` | Мощность пересечения словарей          |
| `total_unique_words`  | `int` | Мощность объединения словарей          |

**PlagiarismResponse** — Pydantic-схема HTTP-ответа REST API. Содержит те же поля, что и `PlagiarismResult`, плюс
текстовое поле вердикта:

| Поле                    | Тип     | Описание                             |
|-------------------------|---------|--------------------------------------|
| `doc1_name`             | `str`   | Имя первого документа                |
| `doc2_name`             | `str`   | Имя второго документа                |
| `similarity_percentage` | `float` | Косинусная мера схожести в процентах |
| `is_plagiarism`         | `bool`  | True, если схожесть >= порога        |
| `verdict`               | `str`   | Текстовый вердикт на русском языке   |
| `doc1_word_count`       | `int`   | Количество слов в документе 1        |
| `doc2_word_count`       | `int`   | Количество слов в документе 2        |
| `common_unique_words`   | `int`   | Количество общих уникальных слов     |
| `total_unique_words`    | `int`   | Размер объединённого словаря         |

---

### 2.3. Реализация

#### Инструменты разработки

Разработка велась в среде PyCharm на языке Python 3.11. Управление зависимостями осуществлялось через Poetry. Для
организации внедрения зависимостей использовался IoC-контейнер dishka — библиотека, реализующая паттерн Dependency
Injection для Python-приложений [4].

#### Реализация алгоритма косинусной меры

Центральным компонентом является доменный сервис `CosineSimilarityService`. Ниже приведены ключевые методы.

**Токенизация:**

```python
_TOKEN_RE = re.compile(r"[a-zа-яё]+")


@staticmethod
def _tokenize(text: str) -> list[str]:
    # Приводим к нижнему регистру и извлекаем слова
    return _TOKEN_RE.findall(text.lower())
```

Регулярное выражение сопоставляет любую непрерывную последовательность латинских или кириллических букв, автоматически
отбрасывая знаки препинания, числа и специальные символы.

**Вычисление косинусной меры:**

```python
@staticmethod
def _cosine(freq1: Counter, freq2: Counter) -> float:
    if not freq1 or not freq2:
        return 0.0

    # Объединённый словарь обоих документов
    vocabulary = freq1.keys() | freq2.keys()

    # Скалярное произведение TF-векторов
    dot_product: float = sum(freq1[w] * freq2[w] for w in vocabulary)

    # Евклидовы нормы
    norm1: float = math.sqrt(sum(v * v for v in freq1.values()))
    norm2: float = math.sqrt(sum(v * v for v in freq2.values()))

    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0

    return dot_product / (norm1 * norm2)
```

`Counter` возвращает 0 для отсутствующих ключей, поэтому слова из одного документа автоматически дают нулевой вклад в
скалярное произведение — итерация по всему словарю корректна.

#### Сценарий использования (Use Case)

`PlagiarismCheckUseCase` оркестрирует доменный сервис и формирует DTO результата:

```python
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
        ...
    )
```

#### REST API эндпоинт

Эндпоинт принимает два файла и параметр порога, делегирует выполнение use case через DI-контейнер dishka:

```python
router = APIRouter(route_class=DishkaRoute)


@router.post("/check", response_model=PlagiarismResponse)
def check_plagiarism(
        use_case: FromDishka[PlagiarismCheckUseCase],
        file1: UploadFile = File(...),
        file2: UploadFile = File(...),
        threshold: float = Query(default=70.0, ge=0.0, le=100.0),
) -> PlagiarismResponse:
    content1 = file1.file.read().decode("utf-8")
    content2 = file2.file.read().decode("utf-8")

    doc1 = Document(name=file1.filename, content=content1)
    doc2 = Document(name=file2.filename, content=content2)

    result = use_case.execute(doc1, doc2, threshold)
    ...
```

`DishkaRoute` автоматически разрешает параметры, помеченные `FromDishka[T]`, из контейнера зависимостей, не вмешиваясь в
механизм валидации FastAPI.

#### DI-контейнер

```python
class AppProvider(Provider):
    plagiarism_check_use_case = provide(
        PlagiarismCheckUseCase, scope=Scope.REQUEST
    )


def create_container():
    return make_async_container(AppProvider(), FastapiProvider())
```

`Scope.REQUEST` означает, что экземпляр `PlagiarismCheckUseCase` создаётся заново для каждого HTTP-запроса.
`FastapiProvider` — встроенный провайдер dishka, предоставляющий объекты FastAPI-контекста (Request, Response) в
контейнер.

---

### 2.4. Тестирование и отладка

#### Тестовые данные

Для тестирования были подготовлены три текстовых файла:

| Файл              | Содержание                                           |
|-------------------|------------------------------------------------------|
| `doc1.txt`        | Текст о машинном обучении (~126 слов)                |
| `doc2.txt`        | Переработанный текст о машинном обучении (~107 слов) |
| `doc3_unique.txt` | Текст об истории Древнего Рима (~105 слов)           |

#### Результаты тестирования

**Таблица 1. Результаты сравнения документов**

| Пара документов | Ожидаемый результат        | Фактическая схожесть | Вердикт              |
|-----------------|----------------------------|----------------------|----------------------|
| doc1 vs doc2    | Высокая схожесть (плагиат) | 78.35%               | ПЛАГИАТ ОБНАРУЖЕН    |
| doc1 vs doc3    | Низкая схожесть            | ~49%                 | Плагиат не обнаружен |
| doc2 vs doc3    | Низкая схожесть            | ~47%                 | Плагиат не обнаружен |

Результаты соответствуют ожиданиям: схожие по смыслу и лексике тексты превышают порог 70%, тексты на разные темы
остаются ниже порога.

#### Выявленные ошибки и способы их устранения

**Ошибка 1. Отсутствие валидации параметра `--threshold` в CLI.**

*Описание:* Пользователь мог передать значение порога вне допустимого диапазона (например, `-10` или `150`), что
приводило к некорректному вердикту.

*Устранение:* После парсинга числового значения добавлена явная проверка диапазона:

```python
if not (0.0 <= threshold <= 100.0):
    print("Ошибка: --threshold должен быть в диапазоне от 0 до 100.")
    sys.exit(1)
```

**Ошибка 2. Несовместимость синхронного DI-контейнера с интеграцией dishka–FastAPI.**

*Описание:* Изначально использовался синхронный контейнер `make_container`. Интеграция dishka с FastAPI (
`dishka_depends`) всегда выполняет `await container.get(...)`, ожидая асинхронный контейнер. При использовании
синхронного контейнера возникала ошибка `TypeError: 'PlagiarismCheckUseCase' object can't be awaited`.

*Устранение:* Контейнер заменён на `make_async_container`, провайдер дополнен `FastapiProvider()` согласно официальной
документации [4]:

```python
def create_container():
    return make_async_container(AppProvider(), FastapiProvider())
```

---

### 2.5. Результаты работы

#### CLI

*Рис. 2. Результат работы CLI при обнаружении плагиата* *(ПЛЕЙСХОЛДЕР — скриншот терминала)*

*Рис. 3. Результат работы CLI при отсутствии плагиата* *(ПЛЕЙСХОЛДЕР — скриншот терминала)*

#### REST API

*Рис. 4. Интерактивная документация Swagger UI* *(ПЛЕЙСХОЛДЕР — скриншот браузера)*

*Рис. 5. Результат выполнения запроса в Swagger UI* *(ПЛЕЙСХОЛДЕР — скриншот браузера)*

#### Анализ результатов

Программа корректно выявляет лексически похожие тексты: документы, один из которых является переработкой другого,
получают схожесть 78.35%, что превышает порог 70%. Тексты на принципиально разные темы получают схожесть около 47–49%.
Ненулевое значение для разнотематических документов объясняется наличием общих служебных слов английского языка (
артиклей, предлогов, союзов) — это известное ограничение метода TF без удаления стоп-слов.

---

## 3. ЗАКЛЮЧЕНИЕ

В ходе учебной практики была разработана программа проверки текстовых документов на плагиат. По результатам работы можно
сделать следующие выводы:

1. **По задаче анализа методов.** Изучены основные подходы к определению схожести текстов: fingerprinting, n-граммный
   метод, векторная модель и нейросетевые методы. Для реализации выбрана косинусная мера на TF-векторах как наиболее
   прозрачный и достаточный для решения поставленной задачи алгоритм.

2. **По задаче проектирования.** Спроектирована архитектура на основе Clean Architecture с разделением на слои Domain,
   Application и Presentation. Такая организация кода обеспечивает независимость бизнес-логики от используемых
   фреймворков и упрощает возможные изменения.

3. **По задаче реализации.** Алгоритм косинусной меры реализован полностью самостоятельно с использованием только
   стандартной библиотеки Python. Разработаны два интерфейса: CLI для локального использования и REST API на базе
   FastAPI для интеграции с другими системами.

4. **По задаче тестирования.** В ходе тестирования выявлены и устранены две ошибки: отсутствие валидации параметра
   порога в CLI и несовместимость типа DI-контейнера с асинхронной интеграцией dishka–FastAPI. Программа корректно
   различает схожие и различные тексты.

Цель практики достигнута: программа принимает два документа, вычисляет процент их совпадения и выносит вердикт о наличии
плагиата.

**Сформированные компетенции:** проектирование многослойной архитектуры ПО, реализация алгоритмов обработки текста,
разработка REST API, применение паттерна Dependency Injection, работа с инструментами управления зависимостями.

**Возможные направления улучшения:**

- Применение TF-IDF взвешивания для снижения влияния стоп-слов.
- Добавление поддержки форматов PDF и DOCX.
- Реализация кэширования результатов для повторяющихся документов.
- Добавление семантического анализа на основе языковых моделей.

---

## 4. СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ

*(ПЛЕЙСХОЛДЕР — оформить по ГОСТ 7.1-2003)*

1. [Источник 1]
2. [Источник 2]
3. [Источник 3]
4. [Источник 4]
5. [Источник 5]

---

## ПРИЛОЖЕНИЕ А. ПОЛНЫЙ ИСХОДНЫЙ КОД

### A.1. `plagiarism_checker/domain/entities.py`

```python
from dataclasses import dataclass


@dataclass
class Document:
    """Представляет собой текстовый документ, подлежащий анализу."""

    name: str
    content: str
```

### A.2. `plagiarism_checker/domain/similarity_service.py`

```python
import math
import re
from collections import Counter
from typing import TypedDict

from .entities import Document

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

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """Разбивает текст на токены (слова в нижнем регистре)."""
        return _TOKEN_RE.findall(text.lower())

    def _term_frequencies(self, text: str) -> Counter:
        """Возвращает счётчик частот слов для текста."""
        return Counter(self._tokenize(text))

    @staticmethod
    def _cosine(freq1: Counter, freq2: Counter) -> float:
        if not freq1 or not freq2:
            return 0.0
        vocabulary = freq1.keys() | freq2.keys()
        dot_product: float = sum(freq1[w] * freq2[w] for w in vocabulary)
        norm1: float = math.sqrt(sum(v * v for v in freq1.values()))
        norm2: float = math.sqrt(sum(v * v for v in freq2.values()))
        if norm1 == 0.0 or norm2 == 0.0:
            return 0.0
        return dot_product / (norm1 * norm2)
```

### A.3. `plagiarism_checker/application/dto.py`

```python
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
```

### A.4. `plagiarism_checker/application/use_cases.py`

```python
from ..domain.entities import Document
from ..domain.similarity_service import CosineSimilarityService
from .dto import PlagiarismResult

DEFAULT_THRESHOLD = 70.0


class PlagiarismCheckUseCase:
    """
    Сценарий использования: проверка двух документов на плагиат.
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
```

### A.5. `plagiarism_checker/container.py`

```python
from dishka import Provider, Scope, make_async_container, provide
from dishka.integrations.fastapi import FastapiProvider

from .application.use_cases import PlagiarismCheckUseCase


class AppProvider(Provider):
    plagiarism_check_use_case = provide(PlagiarismCheckUseCase, scope=Scope.REQUEST)


def create_container():
    return make_async_container(AppProvider(), FastapiProvider())
```

### A.6. `plagiarism_checker/presentation/api/schemas.py`

```python
from pydantic import BaseModel, Field


class PlagiarismResponse(BaseModel):
    doc1_name: str
    doc2_name: str
    similarity_percentage: float = Field(
        description="Косинусная мера схожести в процентах [0–100]"
    )
    is_plagiarism: bool = Field(description="True, если схожесть >= порога")
    verdict: str
    doc1_word_count: int
    doc2_word_count: int
    common_unique_words: int
    total_unique_words: int
```

### A.7. `plagiarism_checker/presentation/api/routes.py`

```python
from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from dishka.integrations.fastapi import DishkaRoute, FromDishka

from ...application.use_cases import PlagiarismCheckUseCase
from ...domain.entities import Document
from .schemas import PlagiarismResponse

router = APIRouter(route_class=DishkaRoute)


@router.post("/check", response_model=PlagiarismResponse,
             summary="Проверить два документа на плагиат")
def check_plagiarism(
        use_case: FromDishka[PlagiarismCheckUseCase],
        file1: UploadFile = File(..., description="Первый текстовый документ (UTF-8)"),
        file2: UploadFile = File(..., description="Второй текстовый документ (UTF-8)"),
        threshold: float = Query(default=70.0, ge=0.0, le=100.0),
) -> PlagiarismResponse:
    try:
        content1 = file1.file.read().decode("utf-8")
        content2 = file2.file.read().decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Оба файла должны быть текстовыми в кодировке UTF-8."
        )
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
```

### A.8. `main.py`

```python
from fastapi import FastAPI
from dishka.integrations.fastapi import setup_dishka

from plagiarism_checker.container import create_container
from plagiarism_checker.presentation.api.routes import router


def create_app() -> FastAPI:
    app = FastAPI(
        title="Проверка плагиата",
        description="Определяет схожесть текстовых документов с помощью "
                    "косинусной меры на основе TF-векторов.",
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
```

### A.9. `cli.py`

```python
import sys
from pathlib import Path


def main() -> None:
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

    for path in (file1_path, file2_path):
        if not path.exists():
            print(f"Ошибка: файл не найден — {path}")
            sys.exit(1)

    from plagiarism_checker.domain.entities import Document
    from plagiarism_checker.application.use_cases import PlagiarismCheckUseCase

    doc1 = Document(name=file1_path.name, content=file1_path.read_text(encoding="utf-8"))
    doc2 = Document(name=file2_path.name, content=file2_path.read_text(encoding="utf-8"))

    result = PlagiarismCheckUseCase().execute(doc1, doc2, threshold)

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
```

---

### ПРИЛОЖЕНИЕ Б. ИНСТРУКЦИЯ ПО УСТАНОВКЕ И ЗАПУСКУ

**Требования:** Python 3.11+, Poetry.

**Установка зависимостей:**

```shell
poetry install
```

**Запуск CLI:**

```shell
poetry run python cli.py <файл1> <файл2> [--threshold ПРОЦЕНТ]
```

**Запуск REST API:**

```shell
poetry run uvicorn main:app --reload
```

Интерактивная документация доступна по адресу: `http://localhost:8000/docs`
