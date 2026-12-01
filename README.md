# Service mesh на Flask и Nginx

Два сервиса по две реплики, межсервисные соединения через Nginx по mTLS.
Exchange API запрашивает у Rate Analyst курс рубля к доллару.
Аналитик получает БОЖЕСТВЕННОЕ число у Exchange API и переводит его в самый точный
курс рублей за доллар. Ответ содержит курс и реплики,
участвовавшие в расчёте.

Нужны Python 3.9+, Nginx с `http_ssl_module` и OpenSSL.

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python mesh.py
```

После изменения `configs/` выполните `python generate_nginx.py` — он обновит конфиги в `nginx/`

Сертификаты создаются автоматически

## Проверка

```bash
curl http://127.0.0.1:8001/exchange-rate
```

Маршрут: Exchange API -> Rate Analyst -> Exchange API.
Пример ответа:

```json
{"rate": 81.85, "rate_analyst": "rate-analyst-1", "exchange_api": "exchange-api-2"}
```

