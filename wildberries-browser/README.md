# Поиск Wildberries в Dogoroda

Бэкенд обращается к сервису через локальный Unix-сокет. Firefox один раз открывает белорусскую витрину во временном профиле и получает анонимную cookie `x_wbaas_token`. Сервис хранит её в памяти и выполняет последующие запросы Search API v18 для Минска в BYN через HTTP. Firefox снова запускается после истечения срока cookie или если Wildberries отклонил сохранённую сессию. Ссылки на фото строятся по карте CDN Wildberries.

Запустите из корня проекта с актуальным Firefox, поддерживающим WebDriver BiDi `storage.getCookies`. Проверено на Firefox 162.

```sh
.venv/bin/python -m pip install -r wildberries-browser/requirements.txt
.venv/bin/python wildberries-browser/server.py
```

Оставьте сервис запущенным. В другом терминале выполните `docker compose up -d --build` и включите Wildberries в меню «Магазины». Если Firefox установлен под другим именем, укажите путь через `WILDBERRIES_FIREFOX_BINARY`. При запуске бэкенда без Compose укажите путь к сокету через `WILDBERRIES_BROWSER_SOCKET`.
