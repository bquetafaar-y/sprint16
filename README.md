# Fraud Detection API

REST API на FastAPI, що оцінює ймовірність шахрайства для транзакції за допомогою моделі логістичної регресії.

![tests](https://github.com/bquetafaar-y/sprint16/actions/workflows/tests.yml/badge.svg)

## Запуск

Потрібен Python 3.11. Команди для PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python train_model.py
uvicorn src.main:app --reload
```

`train_model.py` створює `models/model.joblib`. Документація API: http://127.0.0.1:8000/docs

## Ендпоінти

| Метод і шлях | Опис |
|---|---|
| `GET /health` | стан сервісу; `503`, якщо модель не завантажена |
| `POST /v1/predict` | прогноз для однієї транзакції |
| `POST /v1/predict/batch` | прогноз для списку, не більше 50 (інакше `400`) |

Приклад тіла запиту `/v1/predict`:

```json
{
  "user_id": 42,
  "amount": 1500.5,
  "merchant_category": "grocery",
  "location_lat": 50.45,
  "location_lon": 30.52,
  "is_international": false
}
```

Категорії: `grocery`, `electronics`, `travel`, `entertainment`, `other`.

Рівень ризику: `LOW` (< 0.3), `MEDIUM` (0.3 – 0.7), `HIGH` (≥ 0.7). Транзакції з `HIGH` записуються у фоні в `logs/suspicious_transactions.log`.

## Тести

```powershell
python -m pytest tests/ -v
```

Тести також запускаються в GitHub Actions на кожен push.
