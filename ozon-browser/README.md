# Поиск Ozon в Dogoroda

Бэкенд Docker Compose обращается к браузерному сервису на Linux-хосте через Unix-сокет `ozon-browser/browser.sock`. Сервис открывает витрину `ozon.by` в отдельном профиле Chromium на виртуальном экране и читает ответ Composer API в той же сессии.

Для запуска из корня проекта нужны Chromium или Google Chrome, `xvfb-run`, `xauth` и Python. Сервис следует запускать от обычного пользователя.

```sh
.venv/bin/python -m pip install -r ozon-browser/requirements.txt
OZON_CHROMIUM_BINARY=/usr/bin/chromium .venv/bin/python ozon-browser/server.py
```

Для Google Chrome укажите путь к его исполняемому файлу. Оставьте сервис запущенным и выполните `docker compose up -d --build` в другом терминале. После перезагрузки хоста снова запустите браузерный сервис.
