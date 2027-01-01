<table>
<tr>
<td align="center" width="38%">
<img src="frontend/favicon.svg" width="80" alt="">
<h1><strong>buybye</strong></h1>
<em>мы хотели b2b, но получилось bb<br>We wanted B2B, but ended up with BB.</em>
</td>
<td width="62%"><img src="docs/images/buybye.png" width="600" alt="Поиск на компьютере и телефоне"></td>
</tr>
</table>

<p align="center">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-00897B?style=flat-square">
  <img alt="PostgreSQL 15" src="https://img.shields.io/badge/PostgreSQL-15-4169E1?style=flat-square">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-F5AC42?style=flat-square">
  <img alt="Docker Compose" src="https://img.shields.io/badge/Docker_Compose-2463B5?style=flat-square">
</p>

<p align="center"><a href="README.md">English</a></p>

**buybye** собирает предложения белорусских магазинов и маркетплейсов в одной выдаче. Можно искать по названию или коду модели, сравнивать цены в BYN и переходить к продавцу. Интерфейс доступен на русском, белорусском и английском.

## Что влияет на выдачу

- **Источники.** В «Магазинах» можно выбрать целую категорию или отдельные сайты. Чем меньше источников, тем быстрее завершится проверка.
- **Точность.** Неточный поиск допускает перестановку слов и небольшие опечатки. Повышение порога схожести сужает выдачу. В точном режиме важны порядок слов и их соседство.
- **Состояние и цена.** Для б/у включи соответствующий фильтр Куфара. При сравнении обрати внимание на пометки «от», «под заказ» и единицу измерения.

> Запрос `iphone 17` может вернуть и Pro. Если нужна конкретная версия, добавь её в запрос. Если нужен чехол, укажи это явно.

## Путь одного запроса

| Этап | Реализация |
| --- | --- |
| Выбор источников | [Каталог](backend/parsers/catalog.py) задаёт категории, подписи и магазины по умолчанию. |
| Загрузка | Nginx передаёт `/search/` в FastAPI. В [браузере](frontend/app.js) до четырёх обработчиков разбирают очередь магазинов и добавляют карточки по мере готовности. |
| Отбор | [Фильтр](backend/parsers/matching.py) проверяет соответствие запросу. [Слой хранения](backend/database/db_config.py) записывает предложения в PostgreSQL. |
| Сравнение | Для группировки фронтенд передаёт в `POST /search/group` запрос, идентификаторы и версии предложений. Сервер сверяет их с сохранёнными данными. |

### Где экономятся запросы

У каждого магазина свой модуль в [backend/parsers](backend/parsers). При выборе источника важны полнота данных, число сетевых запросов и необходимость запускать браузер.

1. **Готовый JSON.** У [Куфара](backend/parsers/marketplaces/pars_kufar.py) поисковый API возвращает страницы объявлений. Парсер читает поля напрямую.
2. **Карточки в HTML.** У [Moderno](backend/parsers/furniture/pars_moderno.py) цена уже указана в атрибуте `content`. Парсер обрабатывает список целиком и отмечает возможное ограничение выдачи.
3. **Браузерная сессия.** Ozon читает ответы Composer в сессии Chromium. Wildberries использует Firefox для получения сессии, а дальнейшие запросы отправляет по HTTP.

[Аудит магазинов](documentations/STORE_AUDIT_2026-12-31.md) фиксирует проверенные поля, ограничения и случаи, где сравнить задержки не удалось.

### Почему похожие названия остаются отдельно

[Алгоритм группировки](backend/grouping/engine.py) повторно использует разбор одинаковых описаний. [Индекс](backend/grouping/candidates.py) сокращает число пар для сравнения. Чтобы добавить товар в группу, алгоритм сверяет его с каждым уже принятым профилем. Это защищает от цепочки совпадений, когда у одного продавца пропущен объём памяти, а два других явно указали разные объёмы.

## Сборка и запуск

Понадобятся Docker и Compose v2. При первом запуске создай файл настроек из корня проекта.

```sh
cp -n .env.example .env
```

В `.env` задай свой `POSTGRES_PASSWORD` из букв и цифр. Пароль входит в URL подключения. Проверь, что порты `80`, `8000` и `5432` свободны.

```sh
docker compose up -d --build
docker compose ps
```

Открой [buybye](http://localhost). Если список магазинов не загрузился, проверь [ответ API](http://localhost/search/shops) и логи через `docker compose logs backend`. Для остановки выполни `docker compose down`.

**Ozon и Wildberries подключаются отдельно.** Compose монтирует каталоги с Unix-сокетами. Для поиска на этих площадках запусти на хосте нужный сервис по инструкции для [Ozon](ozon-browser/README.md) или [Wildberries](wildberries-browser/README.md).

## Лицензия

[GNU General Public License версии 3](LICENSE) · `GPL-3.0-only`
