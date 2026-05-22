# Система классификации лидов по вероятности покупки

Учебный проект реализует систему, основанную на знаниях, для предметной области
«Классификация потенциальных клиентов».

Компоненты системы:

- backend экспертной системы;
- frontend пользовательского интерфейса;
- сервис машинного обучения;
- база данных.

Архитектура backend соответствует модели:

```text
Router -> Service -> Repository -> Database
```

## Локальный запуск через Docker Compose

```bash
docker compose up --build
```

После запуска:

- frontend: http://localhost:5173
- backend API: http://localhost:8000/docs
- сервис машинного обучения: http://localhost:8001/docs
- PostgreSQL: localhost:5432

## Локальная проверка backend и сервиса машинного обучения

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt -r ml_service/requirements.txt
.venv/bin/pytest backend/tests
.venv/bin/pytest ml_service/tests
```

Проверка обучения модели:

```bash
.venv/bin/python - <<'PY'
import sys
sys.path.insert(0, 'ml_service')
from app.model import ProbabilityClassModel

model = ProbabilityClassModel()
model.train()
print(model.accuracy)
PY
```

Ожидаемая точность на тестовой выборке: `1.0`.

## Локальный запуск отдельных процессов

Backend:

```bash
cd backend
../.venv/bin/uvicorn app.main:app --reload --port 8000
```

Сервис машинного обучения:

```bash
cd ml_service
../.venv/bin/uvicorn app.main:app --reload --port 8001
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Основные термины

В проекте используются термины из документации:

- классы вероятности;
- признаки;
- возможные значения;
- описание признаков класса;
- значение для класса;
- экземпляр лида;
- описание признаков экземпляра;
- значение для экземпляра.
