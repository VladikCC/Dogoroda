# Поиск Ozon в Dogoroda

Бэкенд Docker Compose обращается к браузерному сервису на Linux-хосте через Unix-сокет `ozon-browser/browser.sock`. Сервис открывает витрину `ozon.by` в отдельном профиле Chromium на виртуальном экране и читает ответ Composer API в той же сессии.

Сервис следует по ссылкам `nextPage` и объединяет предложения по артикулу Ozon. Он останавливается в конце выдачи, при повторе ссылки или когда очередная страница не добавила товаров. На один поиск отводится до 30 страниц и до 9 секунд на их загрузку после открытия витрины. Если следующая страница недоступна, бэкенд получает уже собранные предложения и применяет к ним обычный фильтр поиска.

Для запуска из корня проекта нужны Chromium или Google Chrome, `xvfb-run`, `xauth` и Python. Сервис следует запускать от обычного пользователя.

```sh
.venv/bin/python -m pip install -r ozon-browser/requirements.txt
OZON_CHROMIUM_BINARY=/usr/bin/chromium .venv/bin/python ozon-browser/server.py
```

Для Google Chrome укажите путь к его исполняемому файлу. Оставьте сервис запущенным и выполните `docker compose up -d --build` в другом терминале. После перезагрузки хоста снова запустите браузерный сервис.

## Автозапуск через systemd в Niri

Если сервис уже работает через systemd, второй экземпляр вручную запускать не нужно. Чтобы Chrome получал окружение рабочего стола при каждом входе, используйте в пользовательском файле `dogoroda-ozon-browser.service` следующие настройки, сохраняя секцию `[Service]` с путями к Python и Chrome.

```ini
[Unit]
PartOf=graphical-session.target
After=graphical-session-pre.target niri.service

[Install]
WantedBy=graphical-session.target
```

При замене `WantedBy=default.target` обновите привязку и перезапустите сервис из графической сессии.

```sh
systemctl --user reenable dogoroda-ozon-browser.service
systemctl --user restart dogoroda-ozon-browser.service
journalctl --user-unit dogoroda-ozon-browser.service -n 20
```
