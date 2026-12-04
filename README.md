# 📚 RAG-ассистент по документам

> Локальный ассистент, который отвечает на вопросы **по вашим документам** (PDF, DOCX, TXT, MD).
> Использует RAG (Retrieval-Augmented Generation): находит релевантные фрагменты в ваших файлах
> и передаёт их LLM для генерации ответа со ссылками на источники.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-green?logo=flask&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-1.8-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## ✨ Возможности

- 📂 **Загрузка папки или отдельных файлов** прямо через браузер (drag & drop)
- 🔍 **Семантический поиск** по документам: FAISS + `sentence-transformers` (multilingual)
- 🤖 **Генерация ответов** через OpenAI API или локальную модель (`llama.cpp` / GGUF)
- 🎯 **Ссылки на источники** в каждом ответе — видно, из какого файла и фрагмента взят ответ
- 🔒 **Приватность**: документы не покидают ваш компьютер (при использовании локальной LLM)
- 🌐 Простой веб-интерфейс на `127.0.0.1:5000` — без облаков и аккаунтов
- 💾 Индекс и метаданные сохраняются на диск — перезапуск не требует повторной индексации

---

## 🖼 Скриншот

> _Добавьте сюда свой скриншот — `docs/screenshot.png`._

---

## 🚀 Быстрый старт

### 1. Клонируйте репозиторий

```bash
git clone https://github.com/ВАШ_ЛОГИН/rag-assistant.git
cd rag-assistant
```

### 2. Создайте виртуальное окружение

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Установите зависимости

```bash
pip install -r requirements.txt
```

> 💡 Первый запуск скачает модель эмбеддингов (~450 МБ) в `~/.cache/huggingface/`.
> Это одноразово — далее работает офлайн.

### 4. Настройте LLM (выберите один вариант)

#### Вариант A. OpenAI API — проще всего

```bash
# Windows
set OPENAI_API_KEY=sk-...

# Linux / macOS
export OPENAI_API_KEY=sk-...
```

#### Вариант B. Локальная модель (полностью офлайн)

1. Скачайте `.gguf`-модель, например:
   - [Qwen2.5-7B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF) (~4.5 ГБ, Q4_K_M)
   - [Llama-3.1-8B-Instruct-GGUF](https://huggingface.co/MaziyarPanahi/Llama-3.1-8B-Instruct-GGUF)
   - [Gemma-2-2B-it-GGUF](https://huggingface.co/bartowski/gemma-2-2b-it-GGUF) (~1.5 ГБ, для слабых машин)
2. Положите файл в папку `models/`.
3. Укажите путь и включите режим:

```bash
# Windows
set USE_LOCAL_LLM=true
set LOCAL_MODEL_PATH=models\model.gguf

# Linux / macOS
export USE_LOCAL_LLM=true
export LOCAL_MODEL_PATH=models/model.gguf
```

### 5. Запустите

```bash
python run.py
```

Откройте 👉 <http://127.0.0.1:5000>

---

## 📁 Структура проекта

```
rag-assistant/
├── app.py                  # Flask: маршруты /api/upload, /api/ask, /api/stats
├── run.py                  # точка входа
├── config.py               # все настройки
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── rag/
│   ├── __init__.py
│   ├── loader.py           # извлечение текста (PDF/DOCX/TXT/MD)
│   ├── chunker.py          # нарезка на перекрывающиеся чанки
│   ├── indexer.py          # FAISS + метаданные, сохранение на диск
│   └── llm.py              # OpenAI API или llama-cpp-python
├── templates/
│   └── index.html          # UI
├── static/
│   ├── style.css
│   └── script.js
├── documents/              # сюда складываются файлы (в .gitignore)
│   └── .gitkeep
└── models/                 # сюда кладутся .gguf (в .gitignore)
    └── .gitkeep
```

---

## 📖 Как пользоваться

1. Перетащите папку с документами в левую панель (или нажмите «Выбрать папку»).
2. Дождитесь окончания индексации — появятся счётчики документов и фрагментов.
3. Задавайте вопросы в поле справа.
4. В ответе будут ссылки на источники вида `файл.pdf#a1b2c3`.

Поддерживаемые форматы:

| Формат | Что нужно |
|--------|-----------|
| `.pdf` | текстовый PDF (не сканы) |
| `.docx` | Microsoft Word |
| `.txt` | обычный текст, UTF-8 |
| `.md` | Markdown |

> ❗ Сканированные PDF (изображения) требуют OCR — пока не поддерживаются.
> Pull request'ы с `tesseract.js`/`ocrmypdf` приветствуются!

---

## 🧠 Как это работает

```
┌─────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────┐
│  Файлы      │───▶│ Извлечение   │───▶│  Чанкинг     │───▶│ Эмбеддинги│
│ PDF/DOCX/.. │    │ текста       │    │ 800/150      │    │ MiniLM   │
└─────────────┘    └──────────────┘    └──────────────┘    └────┬─────┘
                                                                │
                                                                ▼
┌─────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────┐
│  Ответ +    │◀───│  LLM         │◀───│ Top-K чанков │◀───│  FAISS   │
│  источники  │    │  (GPT/GGUF)  │    │  (k=4)       │    │  индекс  │
└─────────────┘    └──────────────┘    └──────────────┘    └──────────┘
```

| Этап | Инструмент | Что делает |
|------|-----------|-----------|
| Извлечение | `pypdf`, `python-docx` | достаёт текст из файлов |
| Чанкинг | `rag/chunker.py` | режет на куски по 800 символов с перекрытием 150 |
| Эмбеддинги | `sentence-transformers` | `paraphrase-multilingual-MiniLM-L12-v2` (384-dim) |
| Поиск | `faiss-cpu` | `IndexFlatIP` (косинусное сходство) |
| Генерация | OpenAI / `llama-cpp-python` | отвечает по контексту |

---

## ⚙️ Конфигурация

Все параметры — в `config.py`:

| Параметр | По умолчанию | Описание |
|----------|--------------|----------|
| `CHUNK_SIZE` | `800` | размер чанка в символах |
| `CHUNK_OVERLAP` | `150` | перекрытие между чанками |
| `MIN_CHUNK_LEN` | `50` | минимальная длина чанка |
| `TOP_K` | `4` | сколько чанков идёт в контекст LLM |
| `EMBED_MODEL_NAME` | `paraphrase-multilingual-MiniLM-L12-v2` | модель эмбеддингов |
| `USE_LOCAL_LLM` | `false` | `true` → использовать GGUF |
| `LOCAL_MODEL_PATH` | `models/model.gguf` | путь к GGUF-модели |
| `OPENAI_MODEL` | `gpt-4o-mini` | модель OpenAI |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | адрес сервера |
| `MAX_UPLOAD_MB` | `200` | лимит размера файла |

### Переменные окружения

| Переменная | Назначение |
|------------|-----------|
| `OPENAI_API_KEY` | ключ OpenAI (обязателен, если `USE_LOCAL_LLM=false`) |
| `OPENAI_MODEL` | переопределить модель OpenAI |
| `USE_LOCAL_LLM` | `true` / `false` |
| `LOCAL_MODEL_PATH` | путь к `.gguf` |

---

## 🛠 Требования

| Компонент | Минимум | Комфорт |
|-----------|---------|---------|
| Python | 3.10 | 3.11+ |
| RAM (эмбеддинги) | 4 ГБ | 8 ГБ |
| RAM (локальная LLM) | 8 ГБ | 16 ГБ |
| Диск (эмбеддинги) | 500 МБ | — |
| Диск (GGUF 7B Q4) | 4.5 ГБ | — |

---

## 🧪 API

Все эндпоинты возвращают JSON.

### `POST /api/upload`

Загрузка файлов (`multipart/form-data`, поле `files`).

```json
{
  "ok": true,
  "chunks_added": 42,
  "total_chunks": 120,
  "total_docs": 3,
  "skipped": []
}
```

### `POST /api/ask`

```json
{ "question": "Что сказано про срок действия договора?" }
```

```json
{
  "answer": "Согласно [договор.pdf#a1b2c3], срок действия — 12 месяцев…",
  "sources": [
    { "file": "договор.pdf", "id": "a1b2c3", "score": 0.87, "preview": "…" }
  ]
}
```

### `GET /api/stats`

```json
{ "documents": 3, "chunks": 120 }
```

### `POST /api/clear`

Удаляет все документы и индекс.

---

## 🐳 Docker (опционально)

```dockerfile
# Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "run.py"]
```

```bash
docker build -t rag-assistant .
docker run --rm -p 5000:5000 -e OPENAI_API_KEY=sk-... rag-assistant
```

---

## 🗺 Планы развития

- [ ] OCR для сканированных PDF (`ocrmypdf` / `tesseract`)
- [ ] Multi-turn диалог с историей
- [ ] Гибридный поиск: BM25 + FAISS
- [ ] Переранжирование через `cross-encoder`
- [ ] Экспорт чата в Markdown
- [ ] Десктопная обёртка на PyQt / pywebview
- [ ] Поддержка `.xlsx`, `.pptx`, `.epub`

---

## 🤝 Как внести вклад

1. Форкните репозиторий
2. Создайте ветку: `git checkout -b feature/my-feature`
3. Закоммитьте: `git commit -m "feat: my feature"`
4. Пуш: `git push origin feature/my-feature`
5. Откройте Pull Request

Приветствуются баг-репорты и предложения в Issues.

---

## ❓ FAQ

**Вопрос: документы уходят в интернет?**
Ответ: только если `USE_LOCAL_LLM=false` — тогда в OpenAI отправляются **найденные фрагменты + вопрос**, а не файлы целиком. При `USE_LOCAL_LLM=true` ничего не покидает компьютер.

**Вопрос: нужна ли GPU?**
Ответ: нет. `faiss-cpu` и `sentence-transformers` работают на CPU. GGUF-модели тоже (медленнее, но работают).

**Вопрос: почему ответы неточные?**
Ответ: попробуйте уменьшить `CHUNK_SIZE` (например, до 500), увеличить `TOP_K` (до 6–8), или заменить модель эмбеддингов на `intfloat/multilingual-e5-base`.

**Вопрос: индекс не обновляется после добавления файлов?**
Ответ: индекс обновляется автоматически при загрузке. Если что-то сломалось — нажмите «Очистить базу» и загрузите снова.

---

## 📝 Лицензия

Распространяется под лицензией **MIT** — см. [LICENSE](LICENSE).

---

## 🙏 Благодарности

Проект стоит на плечах этих замечательных библиотек:

- [sentence-transformers](https://www.sbert.net/) — эмбеддинги
- [FAISS](https://github.com/facebookresearch/faiss) — векторный поиск
- [llama-cpp-python](https://github.com/abetlen/llama-cpp-python) — локальные LLM
- [Flask](https://flask.palletsprojects.com/) — веб-сервер
- [pypdf](https://pypdf.readthedocs.io/) · [python-docx](https://python-docx.readthedocs.io/) — парсинг документов

---

<p align="center">
  Сделано с ❤️ для тех, кто ценит приватность
</p>
