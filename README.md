# AI Job Assistant MVP

Готовое MVP веб-приложение для адаптации отклика под конкретную вакансию.

## Возможности

- Загрузка резюме в формате PDF или DOCX
- Вставка текста вакансии
- Генерация:
  - персонализированного сопроводительного письма
  - адаптированного блока «О себе»
  - списка релевантных навыков
- Показ статуса прогресса во время генерации
- Действия с результатом: копирование по блокам, `Copy all`, скачивание в `.txt`
- Ограничение размера файла: 5MB
- Ограничение длины текста вакансии: 20 000 символов
- In-memory rate limit для `/generate` (настраивается)
- Обработка данных только в памяти (без сохранения на диск)
- Понятные сообщения об ошибках в API и UI

## Технологии

- Backend: FastAPI, Uvicorn, Pydantic, pdfplumber, python-docx, OpenAI SDK
- Frontend: React (Vite), TailwindCSS, Axios

## Структура проекта

```text
backend/
  main.py
  llm_service.py
  rate_limiter.py
  resume_parser.py
  requirements.txt
  .env.example
frontend/
  package.json
  .env.example
  tailwind.config.js
  postcss.config.js
  vite.config.js
  index.html
  src/
    App.jsx
    main.jsx
    index.css
    components/
      Form.jsx
      ResultBlock.jsx
README.md
```

## Запуск backend

1. Создать и активировать виртуальное окружение:

```bash
cd backend
python3.11 -m venv .venv
source .venv/bin/activate
```

2. Установить зависимости:

```bash
pip install -r requirements.txt
```

3. Создать `.env`:

```bash
cp .env.example .env
```

Минимально нужно указать:
- `OPENAI_API_KEY`

Опциональные параметры:
- `OPENAI_MODEL` (по умолчанию `gpt-4.1-mini`)
- `CORS_ORIGINS` (через запятую, например `http://localhost:5173,http://127.0.0.1:5174`)
- `CORS_ORIGIN_REGEX` (по умолчанию разрешает localhost и 127.0.0.1 на любом порту)
- `RATE_LIMIT_MAX_REQUESTS` (по умолчанию `10`)
- `RATE_LIMIT_WINDOW_SECONDS` (по умолчанию `60`)

4. Запуск backend:

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Проверка:
- `http://127.0.0.1:8000/health` должен вернуть `{"status":"ok"}`.

## Запуск frontend

1. Установить зависимости:

```bash
cd frontend
npm install
```

2. Создать `.env`:

```bash
cp .env.example .env
```

Рекомендуемая настройка:
- `VITE_API_BASE_URL=http://127.0.0.1:8000`

3. Запуск frontend:

```bash
npm run dev -- --host 127.0.0.1 --port 5173
```

Открыть в браузере:
- `http://127.0.0.1:5173`

## API

### `POST /generate`

Формат: `multipart/form-data`

Поля:
- `resume_file`: файл PDF или DOCX, до 5MB
- `job_description`: строка с текстом вакансии

Пример ответа:

```json
{
  "cover_letter": "...",
  "about_me": "...",
  "relevant_skills": ["...", "..."]
}
```

## Безопасность и данные

- Резюме и текст вакансии обрабатываются только в памяти.
- Загруженные файлы и результаты генерации не сохраняются на диск.
- Текст резюме не логируется.
