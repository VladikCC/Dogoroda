# Группировка товаров · проверка источников 28.12.2026

[Контрольные запросы](#stores) · [Nothing Phone](#nothing) · [Другие категории](#other)

Запустил 234 функции из реестра SHOP_PARSERS с fuzzy_search=True, inaccuracy=10 и временной SQLite. Первые запросы взяты из [проверки фото](PHOTO_AUDIT_2026-12-27.csv). После подключения системного lxml повторил запросы, которым не хватало HTML-парсера. Для девяти источников проверил ещё один запрос. Указаны результаты вызова парсера после фильтрации, без проверки наличия, корзины, доставки и каждой страницы продавца. Ошибка вызова не означает, что магазин не работает.

* Первый проход с доступными зависимостями дал 8046 строк от 220 источников, три пустых ответа и 11 ошибок.
* С дополнительными контрольными запросами карточки вернули 225 из 234 источников. Поиск телефонов и точечные проверки других категорий считаются отдельно.
* 145 файлов парсеров содержат HtmlSearch(...), 21 упоминает woo_offers. Это подсчёт по коду. Дополнительные поля ответов проверялись выборочно.
* Цены в BYN отражают ответы на момент проверки. У агрегатора цена может быть минимальной по нескольким продавцам. В таблицах указаны источники, их число не равно числу уникальных продавцов.

<a id="nothing"></a>
## Nothing Phone (3a)

Запрос `nothing phone 3a` в 21 источнике. mts — 0, 21vek — 8, 1k — 10, 5element — 6, foxstore — 7, onliner — 10, xistore — 0, shopby — 25, silaby — 0, texnomir — 0, toptech — 0, mobistore — 0, a1 — 0, ultra — 4, 24shop — 0, bystore — 0, theapple — 0, dns — 0, mi — 0, 224 — 0, 4mobile — 0.

Временный разбор только для этой серии. Убрал скобки и повтор бренда, привёл регистр, ё и обозначения памяти к одному виду. Проверил полное название по шаблону смартфона. Ключ состоит из серии, версии, отметки eSIM, пары RAM/накопитель и цвета. Отсутствие отметки eSIM не доказывает её отсутствия в устройстве. Строки без цвета оставлены отдельно. Это демонстрация на конкретной выдаче, без независимой проверки идентичности по коду производителя.

57 строк смартфонов → 23 группы, включая одиночные. Ещё 13 строк аксессуаров оставлены по одной. Итого 36 видимых карточек и 34 дополнительных предложения. В каждой группе первой идёт минимальная заявленная цена. Для Shop.by приведён домен назначения.

| Предварительная группа | Строк | Минимум | Источники и цены |
|---|---:|---:|---|
| 3a 12/256 белый | 6 | 1119.00 | foxstore 1119.00, onliner 1520.00, ultra 1520.00, shopby → tehnodrom.by 1650.00, shopby → e-stock.by 1665.97, 5element 1716.00 |
| 3a 12/256 синий | 3 | 1119.00 | foxstore 1119.00, ultra 1599.00, shopby → tehnodrom.by 1650.00 |
| 3a 12/256 цвет не указан | 1 | 1000.00 | 1k 1000.00 |
| 3a 12/256 черный | 4 | 1099.00 | foxstore 1099.00, onliner 1599.00, ultra 1599.00, shopby → tehnodrom.by 1650.00 |
| 3a 8/128 белый | 4 | 1059.00 | foxstore 1059.00, shopby → tehnodrom.by 1105.70, shopby → www.spx.by 1108.00, onliner 1240.00 |
| 3a 8/128 синий | 1 | 1059.00 | foxstore 1059.00 |
| 3a 8/128 цвет не указан | 1 | 952.00 | 1k 952.00 |
| 3a 8/128 черный | 8 | 1088.20 | shopby → tehnodrom.by 1088.20, shopby → www.spx.by 1104.00, onliner 1162.48, shopby → www.gsmpro.by 1162.48, 5element 1319.00, shopby → 1teh.by 1399.00, ultra 1399.00, shopby → tevio.by 1524.00 |
| 3a lite 8/128 белый | 3 | 880.00 | shopby → tehnodrom.by 880.00, 5element 1057.00, onliner 1057.00 |
| 3a lite 8/128 цвет не указан | 1 | 860.00 | 1k 860.00 |
| 3a lite 8/128 черный | 2 | 907.00 | shopby → tehnodrom.by 907.00, onliner 940.00 |
| 3a lite 8/256 белый | 4 | 799.00 | foxstore 799.00, shopby → technoimpuls.by 950.00, shopby → tehnodrom.by 950.00, onliner 1038.00 |
| 3a lite 8/256 цвет не указан | 1 | 950.00 | 1k 950.00 |
| 3a lite 8/256 черный | 6 | 799.00 | foxstore 799.00, shopby → technoimpuls.by 950.00, shopby → tehnodrom.by 950.00, shopby → gadgetpro.by 950.00, onliner 1029.00, 21vek 1119.00 |
| 3a lite esim 8/128 белый | 2 | 1165.00 | shopby → active.shop.by 1165.00, shopby → tehnodrom.by 1165.00 |
| 3a lite esim 8/128 цвет не указан | 1 | 1165.00 | 1k 1165.00 |
| 3a lite esim 8/128 черный | 1 | 1165.00 | shopby → tehnodrom.by 1165.00 |
| 3a lite esim 8/256 белый | 1 | 1245.00 | shopby → tehnodrom.by 1245.00 |
| 3a lite esim 8/256 цвет не указан | 1 | 930.00 | 1k 930.00 |
| 3a lite esim 8/256 черный | 1 | 1245.00 | shopby → tehnodrom.by 1245.00 |
| 3a pro 12/256 серый | 2 | 1400.00 | shopby → technoimpuls.by 1400.00, onliner 1452.00 |
| 3a pro 12/256 цвет не указан | 1 | 1160.00 | 1k 1160.00 |
| 3a pro 12/256 черный | 2 | 1400.00 | shopby → technoimpuls.by 1400.00, onliner 1600.00 |

<details><summary>Все 70 исходных названий и решения</summary>

| Группа | Источник | BYN | Название |
|---|---|---:|---|
| 3a 12/256 белый | foxstore | 1119.00 | Смартфон Nothing Phone 3a 12GB/256GB Белый |
| 3a 12/256 белый | onliner | 1520.00 | Телефон Nothing Phone (3a) 12GB/256GB (белый) |
| 3a 12/256 белый | ultra | 1520.00 | Телефон Nothing Phone (3a) 12GB/256GB (белый) |
| 3a 12/256 белый | shopby → tehnodrom.by | 1650.00 | Смартфон Nothing Phone (3a) 12GB/256GB (белый) |
| 3a 12/256 белый | shopby → e-stock.by | 1665.97 | Смартфон Nothing Phone (3a) 12GB/256GB (белый) |
| 3a 12/256 белый | 5element | 1716.00 | Nothing Смартфон Nothing Phone (3a) 12GB/256GB (белый) |
| 3a 12/256 синий | foxstore | 1119.00 | Смартфон Nothing Phone 3a 12GB/256GB Синий |
| 3a 12/256 синий | ultra | 1599.00 | Телефон Nothing Phone (3a) 12GB/256GB (синий) |
| 3a 12/256 синий | shopby → tehnodrom.by | 1650.00 | Смартфон Nothing Phone (3a) 12GB/256GB (синий) |
| 3a 12/256 цвет не указан | 1k | 1000.00 | Nothing Phone (3a) 12/256GB |
| 3a 12/256 черный | foxstore | 1099.00 | Смартфон Nothing Phone 3a 12GB/256GB Черный |
| 3a 12/256 черный | onliner | 1599.00 | Телефон Nothing Phone (3a) 12GB/256GB (черный) |
| 3a 12/256 черный | ultra | 1599.00 | Телефон Nothing Phone (3a) 12GB/256GB (черный) |
| 3a 12/256 черный | shopby → tehnodrom.by | 1650.00 | Смартфон Nothing Phone (3a) 12GB/256GB (черный) |
| 3a 8/128 белый | foxstore | 1059.00 | Смартфон Nothing Phone 3a 8GB/128GB Белый |
| 3a 8/128 белый | shopby → tehnodrom.by | 1105.70 | Смартфон Nothing Phone (3a) 8GB/128GB (белый) |
| 3a 8/128 белый | shopby → www.spx.by | 1108.00 | Телефон Nothing Phone (3a) 8GB/128GB (белый) |
| 3a 8/128 белый | onliner | 1240.00 | Телефон Nothing Phone (3a) 8GB/128GB (белый) |
| 3a 8/128 синий | foxstore | 1059.00 | Смартфон Nothing Phone 3a 8GB/128GB Синий |
| 3a 8/128 цвет не указан | 1k | 952.00 | Nothing Phone (3a) 8/128GB |
| 3a 8/128 черный | shopby → tehnodrom.by | 1088.20 | Смартфон Nothing Phone (3a) 8GB/128GB (черный) |
| 3a 8/128 черный | shopby → www.spx.by | 1104.00 | Телефон Nothing Phone (3a) 8GB/128GB (черный) |
| 3a 8/128 черный | onliner | 1162.48 | Телефон Nothing Phone (3a) 8GB/128GB (черный) |
| 3a 8/128 черный | shopby → www.gsmpro.by | 1162.48 | Телефон Nothing Phone (3a) 8GB/128GB (черный) |
| 3a 8/128 черный | 5element | 1319.00 | Nothing Смартфон Nothing Phone (3a) 8GB/128GB (черный) |
| 3a 8/128 черный | shopby → 1teh.by | 1399.00 | Мобильный телефон Nothing Phone (3a) 8GB/128GB (черный) |
| 3a 8/128 черный | ultra | 1399.00 | Телефон Nothing Phone (3a) 8GB/128GB (черный) |
| 3a 8/128 черный | shopby → tevio.by | 1524.00 | Телефон Nothing Phone (3a) 8GB/128GB (черный) |
| 3a lite 8/128 белый | shopby → tehnodrom.by | 880.00 | Смартфон Nothing Phone (3a) Lite 8GB/128GB (белый) |
| 3a lite 8/128 белый | 5element | 1057.00 | Nothing Смартфон Nothing Phone (3a) Lite 8GB/128GB (белый) |
| 3a lite 8/128 белый | onliner | 1057.00 | Телефон Nothing Phone (3a) Lite 8GB/128GB (белый) |
| 3a lite 8/128 цвет не указан | 1k | 860.00 | Nothing Phone (3a) Lite 8/128GB |
| 3a lite 8/128 черный | shopby → tehnodrom.by | 907.00 | Смартфон Nothing Phone (3a) Lite 8GB/128GB (черный) |
| 3a lite 8/128 черный | onliner | 940.00 | Телефон Nothing Phone (3a) Lite 8GB/128GB (черный) |
| 3a lite 8/256 белый | foxstore | 799.00 | Смартфон Nothing Phone 3a Lite 8GB/256GB Белый |
| 3a lite 8/256 белый | shopby → technoimpuls.by | 950.00 | Смартфон Nothing Phone (3a) Lite 8GB/256GB (белый) |
| 3a lite 8/256 белый | shopby → tehnodrom.by | 950.00 | Смартфон Nothing Phone (3a) Lite 8GB/256GB (белый) |
| 3a lite 8/256 белый | onliner | 1038.00 | Телефон Nothing Phone (3a) Lite 8GB/256GB (белый) |
| 3a lite 8/256 цвет не указан | 1k | 950.00 | Nothing Phone (3a) Lite 8/256GB |
| 3a lite 8/256 черный | foxstore | 799.00 | Смартфон Nothing Phone 3a Lite 8GB/256GB Черный |
| 3a lite 8/256 черный | shopby → technoimpuls.by | 950.00 | Смартфон Nothing Phone (3a) Lite 8GB/256GB (черный) |
| 3a lite 8/256 черный | shopby → tehnodrom.by | 950.00 | Смартфон Nothing Phone (3a) Lite 8GB/256GB (черный) |
| 3a lite 8/256 черный | shopby → gadgetpro.by | 950.00 | Телефон Nothing Phone (3a) Lite 8GB/256GB (черный) |
| 3a lite 8/256 черный | onliner | 1029.00 | Телефон Nothing Phone (3a) Lite 8GB/256GB (черный) |
| 3a lite 8/256 черный | 21vek | 1119.00 | Смартфон Nothing Phone (3a) Lite 8GB/256GB (черный) |
| 3a lite esim 8/128 белый | shopby → active.shop.by | 1165.00 | Смартфон Nothing Phone (3a) Lite eSIM 8GB/128GB (белый) |
| 3a lite esim 8/128 белый | shopby → tehnodrom.by | 1165.00 | Смартфон Nothing Phone (3a) Lite eSIM 8GB/128GB (белый) |
| 3a lite esim 8/128 цвет не указан | 1k | 1165.00 | Nothing Phone (3a) Lite eSim 8/128GB |
| 3a lite esim 8/128 черный | shopby → tehnodrom.by | 1165.00 | Смартфон Nothing Phone (3a) Lite eSIM 8GB/128GB (черный) |
| 3a lite esim 8/256 белый | shopby → tehnodrom.by | 1245.00 | Смартфон Nothing Phone (3a) Lite eSIM 8GB/256GB (белый) |
| 3a lite esim 8/256 цвет не указан | 1k | 930.00 | Nothing Phone (3a) Lite eSim 8/256GB |
| 3a lite esim 8/256 черный | shopby → tehnodrom.by | 1245.00 | Смартфон Nothing Phone (3a) Lite eSIM 8GB/256GB (черный) |
| 3a pro 12/256 серый | shopby → technoimpuls.by | 1400.00 | Смартфон Nothing Phone (3a) Pro 12GB/256GB (серый) |
| 3a pro 12/256 серый | onliner | 1452.00 | Телефон Nothing Phone (3a) Pro 12GB/256GB (серый) |
| 3a pro 12/256 цвет не указан | 1k | 1160.00 | Nothing Phone (3a) Pro 12/256GB |
| 3a pro 12/256 черный | shopby → technoimpuls.by | 1400.00 | Смартфон Nothing Phone (3a) Pro 12GB/256GB (черный) |
| 3a pro 12/256 черный | onliner | 1600.00 | Телефон Nothing Phone (3a) Pro 12GB/256GB (черный) |
| Отдельный аксессуар | 21vek | 14.00 | Защитное стекло для телефона Mietubl Super-D для Nothing Phone (3a) Lite/CMF Phone 2 Pro |
| Отдельный аксессуар | 21vek | 14.50 | Защитное стекло для телефона Bingo Mietubl Super-D для Nothing Phone (3a)/(3a) Pro |
| Отдельный аксессуар | 21vek | 42.50 | Набор защитных стекол для телефона Ringke Camera Full Cover для Nothing Phone 3a (2шт) |
| Отдельный аксессуар | 21vek | 42.50 | Набор защитных стекол для телефона Ringke Camera Tempered Glass для Nothing Phone 3a Pro (2шт) |
| Отдельный аксессуар | 1k | 50.53 | Защитное стекло Ringke Easy Slide 2шт для Nothing Phone (3A) / (3A) Pro |
| Отдельный аксессуар | 1k | 57.00 | Ringke Fusion X для Nothing Phone (3A) Pro Black |
| Отдельный аксессуар | 1k | 57.69 | Ringke Fusion X для Nothing Phone (3A) Black |
| Отдельный аксессуар | 21vek | 59.50 | Набор защитных стекол для телефона Ringke Easy Slide для Nothing Phone 3a/3a Pro (2шт) |
| Отдельный аксессуар | 5element | 60.00 | Ringke Чехол Ringke FUSION X для Nothing Phone (3a) Pro BLACK |
| Отдельный аксессуар | 5element | 61.00 | Ringke Чехол Ringke FUSION X для Nothing Phone (3a) BLACK |
| Отдельный аксессуар | 5element | 64.00 | Ringke Защитное стекло Ringke EASY SLIDE 2шт для Nothing Phone (3a) |
| Отдельный аксессуар | 21vek | 65.00 | Чехол-накладка Ringke Fusion X Для Nothing Phone 3a (черный) |
| Отдельный аксессуар | 21vek | 65.00 | Чехол-накладка Ringke Fusion X Для Nothing Phone 3a Pro (черный) |

</details>

<a id="other"></a>
## Другие категории

* По запросу LEGO 42197 [21vek](https://21vek.by/construction_toys/technic42197_lego_9545943.html) вернул «Конструктор Lego Technic Экскаватор-погрузчик 42197» за 45,47. [Детмир](https://detmir.by/product/index/id/6650165/) и [Onliner](https://catalog.onliner.by/buildingkit/lego/42197) поставили номер перед названием и дали 47,30 и 60,00 соответственно. 5 элемент вернул пустой результат. Совпадают бренд, номер набора и тип.
* В выдаче [OZ](https://oz.by/boardgames/more1093680.html) есть «Манчкин» и [«Манчкин Делюкс»](https://oz.by/boardgames/more101379456.html). У HobbyGames есть «Манчкин» и «Манчкин: Мемы». Уточнение определяет издание или отдельную игру.
* У 100nout два одинаковых заголовка ThinkPad T570 по 790 ведут на разные карточки с окончаниями 139344 и 139343. Дополнительный запрос WooCommerce для Lenovo вернул категорию Б/У. Разные физические экземпляры стоит оставить отдельно.
* У OMA для кабеля ВВГ-Пнг(А)-LS меняется сечение 3х2,5 и 3х1,5. У Matras ширина Action Classic меняется со 120 до 140. У Пинскдрев угловой «Куби А» имеет обозначение 2ML.6MR, трёхместный — 3MT. Важны порядок размеров, конфигурация и знаки внутри кода.

<a id="stores"></a>
## Контрольные запросы по реестру

Число после запроса показывает количество карточек. В последнем столбце дан один пример, если есть. Для Wildberries локальное подключение к браузерному сервису завершилось FileNotFoundError. Для Ozon и MusicMarket получен HTTP 403. Причина ValueError у silaby в этой проверке не устанавливалась.


### appliances · 23 из 23

| ID | Запрос и результат | Пример |
|---|---|---|
| `220v` | IRSe → 2 | IRSe 1784-PB |
| `310` | Mitsubishi → 2 | Проветриватель Mitsubishi Electric Lossnay VL-100EU-E |
| `600` | Jura → 5 | Кофемашина JURA ENA 5 б/у |
| `akro` | akpo → 100 | Вытяжка AKPO Classic 60 WK-4 ECO (белая) white |
| `bork` | V810 → 5 | Моющая щетка BORK AV810A |
| `brestonline` | Bosch → 24 | Электрический духовой шкаф Bosch Serie 6 HBG536EB4 |
| `btbu` | bosch → 15 | Bosch WFC 1600 |
| `eurotechnika` | bosch → 24 | Индукционная панель Bosch PIF673FB1E |
| `gefestshop` | 6100 → 41 | Газовая плита ПГ 6100-01 |
| `holodilnik` | ATLANT → 20 | Торговый холодильник Atlant ХТ-1006-024 |
| `magazingefest` | 6100 → 16 | Газовая плита GEFEST ПГ 6100-02 0009 |
| `masterdom` | bosch → 20 | Встраиваемая посудомоечная машина Bosch Serie 2 SMV25EX02E |
| `miramax` | xiaomi → 19 | Фильтр Xiaomi Mijia (AFEP7TFM25) для очистителя воздуха Xiaomi Air Purifier 5 (AC-M25-SC), белый (46304) |
| `newton` | samsung → 30 | Стиральная машина Samsung WW80AG6S28AELP |
| `techno` | TECHNO → 24 | Холодильник TECHNO FF2-55N |
| `techshop` | Холодильник → 12 | Холодильник ATLANT МХМ 2826-90 |
| `tecno` | Bosch → 50 | Мясорубка Bosch MFW68640 |
| `tehnomir` | Indesit → 21 | Циркуляционный насос посудомоечной машины Ariston / Indesit VSM-E2 IMQ 257903 482000030500 |
| `tehnozorka` | Samsung → 11 | Смартфон Samsung Galaxy A56 8GB/256GB (серый) |
| `teono` | Samsung → 0, Bosch → 4 | Чаша Bosch MUZ5KR1 |
| `timeshop` | Samsung → 50 | Пылесос Samsung VC5100 |
| `ucenenka` | Bosch → 7 | Электрический духовой шкаф Bosch HBA534EB3 |
| `vtitechno` | dexp → 14 | Аэрогриль DEXP DAF-1807 |

### books_and_stationery · 15 из 15

| ID | Запрос и результат | Пример |
|---|---|---|
| `belkniga` | Пушкин → 55 | РазноцветСтран\Сказки. А. С. Пушкин |
| `chitatel` | тетрадь → 41 | Биология. 8 класс. Тетрадь для лабораторных и практичес... Бедарик Ирина                                             (2026) |
| `delovoy` | степлер → 50 | Степлер Berlingo, скобы №24/6-26/6, 30 л., 120 мм, черный |
| `inkomservis` | бумага → 24 | Альбом для акварели А4 40 л., бумага 160 г-м2, гребень, обложка картон, ЮНЛАНДИЯ, "Полёт" (2 вида), |
| `manera` | бумага → 90 | Бумага для заметок с клеевым краем, 101x150 мм, 100 листов, желтый |
| `marks` | карандаш → 1 | Коробка с карандашами: тексты, рисунки, дизайн |
| `office` | бумага → 19 | Бумага для офисной техники белая "Q-Connect All Round" формат А4, марка С+, 80г/м 500л/пач. |
| `officemag` | бумага → 22 | Бумага А4 "ЯЛIНА" |
| `officeton` | бумага → 32 | Бумага "Q-Connect All Round" |
| `officetonmarket` | бумага → 24 | Бумага "Илим Стандарт", А3, 500 листов, 80 г/м2 |
| `penbox` | staedtler → 6 | Ручки шариковые STAEDTLER ball 432 M |
| `seviar` | игра → 10 | Карандаш 2-х цв.Koh-I-Noor 3433 шестигран.заточ.син+красный. арт. 3433 |
| `store44` | літаратурныя → 1 | Літаратурныя гнёзды Беларусі |
| `syndykznaniy` | тетрадь → 12 | Биология. 10 класс. Тетрадь для лабораторных и практических работ (базовый уровень) ГРИФ |
| `veryby` | бумага → 41 | Бумага туалетная Yanka 60м |

### building_supplies · 39 из 40

| ID | Запрос и результат | Пример |
|---|---|---|
| `areada` | плитка → 2 | Плитка Черепашка |
| `bildshop` | штукатурка → 3 | Штукатурка гипсовая Praktik 30кг |
| `centrpol` | дуб → 600 | Polarwood Дуб Elara White Matt FP 138 |
| `dveritut` | дверь → 24 | Межкомнатная дверь Antique Luxe 3 ДГ Белая эмаль |
| `elswi` | розетка → 40 | Розетка стационарная наружная 113 2Р+РЕ 16А 220В IP44 EKF |
| `estet` | ламинат → 8 | Ламинат Tulesna Selene Parquet 12 Тикаль LF504-32 |
| `gost` | milwaukee → 24 | Автоподача Milwaukee 4932471993 |
| `homelight` | люстра → 24 | Подвесная люстра Cloyd Antrea 11626 |
| `instrument` | bosch → 20 | BOSCH diy Сверло универсальное 10-120/80 (2609255478) Bosch |
| `keramin` | плитка → 20 | Керамическая плитка Керамин Экселент 900х300 |
| `laminado` | ламинат → 20 | Ламинат Ideal Look Дуб Фэшн ID02 |
| `laminate` | ламинат → 20 | Ламинат EGGER Home Large Aqua+ EHL244 Kамень Бургас Коричневый |
| `marketsveta` | люстра → 6 | Подвесная люстра Citilux Латур CL413251 |
| `megaliner` | makita → 20 | Угловая шлифмашина Makita GA5040C |
| `mmg` | bosch → 30 | Аккумуляторы и зарядные устройства для инструмента Аккумулятор Bosch GBA 18В 1600A00163 (1607A3514R) (18В/4 Ah) |
| `newdesign` | бра → 6 | Накладка SYSTEM PS PR NBMX (брашированный матовый никель) |
| `oma` | кабель → 23 | Кабель ВВГ-Пнг(А)-LS 3х2,5(ож)-0,66 (чёрный) |
| `poolstore` | bestway → 5 | Покрытие под бассейн Bestway 58636 (78х78 см) |
| `profdoors` | дверь → 24 | Межкомнатная дверь Исток Дорс Некст 607 |
| `redtool` | milwaukee → 23 | Насадка высоторез для многофункционального привода Milwaukee M18 FOPH-CSA - 4932464957 |
| `santehall` | Grohe → 20 | Комплект инсталляции GROHE Rapid SL 3 в 1 с панелью смыва Skate Cosmopolitan, хром (38772001) и унитазом WeltWasser WW GELBACH 043 GL-WT |
| `santehnikaplus` | смеситель → 24 | Смеситель для кухни со съемным изливом на магните и подключением фильтра питьевой воды Raglo R80.62.09, графит |
| `santime` | смеситель → 24 | Смеситель для кухни Ledeme L4295 |
| `sdelaipokupki` | ламинат → 15 | Ламинат EGGER Pro Classic 32кл 8мм 4-v EPL177 Дуб Сория белый |
| `sfera` | дрель → 4 | FELIMAХ ДА-13/20В(282100100)FELIMAX ДА-13/20В Дрель аккумуляторная, 20 В, 13 мм, 0-450/0-1800,65 Нм, ЗУ, 2 АКБ*2,0 Ач |
| `smartlamp` | люстра → 24 | Citilux Витра-1 CL442530 Люстра потолочная витражная Бронза |
| `stmg` | цемент → 11 | Ceresit CN68 сухая смесь самовыравнивающаяся для стяжек гипсоцементная 25кг |
| `stroimaterial` | кирпич → ConnectionError, цемент → ConnectionError | — |
| `stroybaza` | цемент → 25 | Монтажная смесь Тайфун Мастер "МОНТАЖ" цементная быстросхватывающая, 2кг, шт. |
| `svetilnik` | люстра → 19 | Люстра потолочная светодиодная Rilon 3012/4 CF+RGB (1), 156 Вт, кофейная |
| `svetstudio` | люстра → 12 | Люстра потолочная YW333/6 хром |
| `thedoors` | ручка → 40 | Ручка дверная Puerto «Пиньолата» (никель матовый) |
| `toolsbox` | сверло → 12 | Сверло центровочное MAYKESTAG HSS  DIN 333, форма A, d 1,60 мм |
| `toras` | смеситель → 24 | Смеситель Shevanik S9952 |
| `totaltools` | шуруповерт → 16 | Гайковерт-ударный шуруповерт TOTAL TIWLI20208 |
| `vanstrong` | valfex → 23 | PE-RT труба 16х2,0 (200) (Valfex) красный* |
| `vityaztools` | дрель → 9 | E0162 Аккумуляторная дрель бесщеточная ударная PROFIPOWER MKDHP-18V |
| `vodopad` | ванна → 30 | Акриловая ванна Asten Readle Orion AR0410-15070 (150x70) |
| `yoo` | ламинат → 12 | Ламинат Kastamonu Floorpan Amber Дуб Балтика (FP1105) |
| `zasvetom` | люстра → 40 | 302002/8 / потолочная люстра /латунь Smart |

### electronics · 52 из 53

| ID | Запрос и результат | Пример |
|---|---|---|
| `100nout` | Lenovo → 15 | Ноутбук Lenovo ThinkPad T570 (FHD IPS/i5-7gen/8GB/SSD 256GB) |
| `224` | ryzen → 24 | Процессор AMD Ryzen 5 Pro 5650GE |
| `3db` | Bambu → 22 | Катушка TPU-AMS пластика Bambu lab 1.75 мм 1кг, черная (53101) |
| `4mobile` | xiaomi → 16 | Xiaomi Термокружка-термос Moka S-U45CW, серый |
| `4pc` | ryzen → 20 | Мультимедийный компьютер на базе AMD Ryzen 5 3600 и GeForce GTX 1650 4Gb |
| `a1` | iphone → 20 | Смартфон Apple iPhone 17 256GB белый |
| `amd` | iphone → 20 | Защитное стекло Spigen Optik.Tr ”Ez Fit” Camera Protector 2шт для iPhone 14 / 14 Plus / 15 / 15 Plus Purple |
| `asusshop` | ROG Strix → 23 | Asus ROG Strix B860-A Gaming WiFi |
| `belm` | ноутбук → 10 | Игровой ноутбук Gigabyte Gaming A16 GA63H 3VHK3KZ893SD |
| `byki` | HP → 2 | Hp 15-bw0xx |
| `bystore` | iphone → 9 | Apple iPhone Duo 256GB Ночное небо |
| `comp1` | ryzen → 32 | Процессор AMD Ryzen 3 3200G OEM |
| `cooler` | Компьютер → 4 | Компьютер игровой GameMax |
| `dns` | iphone → 20 | 6.1" Смартфон Apple iPhone 15 128 ГБ черный |
| `dogmacomp` | ryzen → 10 | Процессор AMD Ryzen 3 3200G |
| `e2` | Ryzen → 22 | Процессор AMD Ryzen 5 7600 |
| `ebrest` | canon → 7 | Картридж Hi-Black (HB-FX-10/9/Q2612A) для Canon i-SENSYS MF-4018/4120/4140/4150/4270, 2K |
| `foxstore` | samsung → 8 | Монитор Samsung Essential S3 LS24F320GAIXCI |
| `gtx` | Ryzen → 9 | Мини-ПК Ninkear M6 (AMD Ryzen 3 4300U, 8GB/256GB) |
| `igadget` | iphone → 48 | Apple iPhone 17 Pro Max 1Tb Cosmic Orange |
| `impulsetrade` | Ryzen → 15 | ПЭВМ-308644/Ryzen 5 5600/6-core/16GB/SSD-500GB/RXT 3050 6GB |
| `istore` | iphone → 20 | (RE)CLEAR CASE FOR IPHONE AIR TRANSPARENT, чехол защитн.для iPhone Air |
| `itmarket` | ASUS → 10 | Батарея для ноутбука Pitatel BT-1111 (A41N1308 для Asus X451/X551 (14.4В, 2200мАч) |
| `kseon` | ASUS → ConnectTimeout, hp → ConnectTimeout | — |
| `ladybug` | ryzen → 12 | Процессор AMD Ryzen 3 3200G |
| `life` | iPhone 16 → 8 | Смартфон Apple iPhone 16 128GB чёрный |
| `mi` | xiaomi → 12 | Монитор Xiaomi Mi Gaming Monitor G25i 2026 ELA6734EU |
| `mirpk` | G.Skill → 32 | DDR IV 16Gb KiTof2 PC-25600 3200MHz G.Skill Trident Z NEO (F4-3200C16D-16GTZN) CL16 |
| `mobistock` | iphone → 13 | Apple iPhone 12 Mini 128GB Black, Model A2399, Не Китайский Реф! |
| `mobistore` | iphone → 20 | Apple iPhone 18 Pro Max eSim 2TB |
| `mts` | samsung → 169 | Samsung 65" QE65S85HAEXPY |
| `mwi` | bambu → 24 | 3D-сканер Bambu Lab S1 |
| `mypc` | ASUS → 20 | Ноутбук ASUS ExpertBook B3 G2 BM3406CGA-LY0047 |
| `mystore` | iphone → 14 | iPhone Duo |
| `nbparts` | lenovo → 20 | Lenovo A2107/A2207. Тач скрин 7", Black MCF-070-0388-V7.0 |
| `netbox` | iphone → 21 | Razer Kishi V2 for iPhone |
| `pcmarket` | ryzen → 40 | Компьютер AMD Ryzen 5 5600G ( 1N2037 ) |
| `radiomarket` | кабель → 23 | Кабель-адаптер USB-RS232 |
| `ram` | ryzen → 39 | Компьютер игровой RAMBY Storm на базе процессора AMD Ryzen 5 7600X |
| `reton` | ryzen → 9 | Мини-ПК Ninkear M6 (AMD Ryzen 3 4300U, 8GB/256GB) |
| `rulez` | iphone → 19 | Телефон Apple iPhone 17 256GB (белый) |
| `server` | ryzen → 15 | Процессор AMD Ryzen 3 3200G |
| `strelaonline` | iphone → 20 | Телефон Apple iPhone 16 Pro Max 256GB воcстановленный by ELNU, грейд A (пустынный титан) |
| `technobar` | iphone → 6 | Apple iPhone 15 |
| `tehnobars` | ippon → 29 | IPPON Innova RTB 1500 2028478 |
| `texnomir` | iphone → 48 | Apple iPhone 13 128GB (красный) |
| `theapple` | iphone → 48 | Смартфон Apple iPhone 16 128GB (белый) |
| `toptech` | Xiaomi → 24 | Xiaomi 15 12/512 международная версия (Зеленый) |
| `ttech` | samsung → 2 | Ноутбук Б/У Samsung RV515 |
| `ultra` | iphone → 20 | Смартфон Apple iPhone 15 128GB (черный) |
| `uni` | ryzen → 20 | Процессор  AMD Ryzen 7 3700X |
| `xcore` | ryzen → 24 | Процессор AMD Ryzen 7 7800X3D |
| `xistore` | samsung → 1 | Монитор Samsung LS27D804UAIXCI IPS 4K 27 |

### furniture · 17 из 17

| ID | Запрос и результат | Пример |
|---|---|---|
| `aksamit` | диван → 18 | Диван-кровать Лортон 2 ДК (Nebby 224) 4 кат. |
| `akshome` | стул → 3 | Стул KING KF, ECO, черный |
| `ami` | диван → 3 | Диван-кровать угловой "Николетти Люкс" (Независимый пружинный блок) |
| `askona` | матрас → 20 | Матрас анатомический Serta Atlanta Medium 80x200 |
| `belmebel` | диван → 100 | Диван Сити Комбо-2 вар 140L(R).4.100R(L) |
| `gomeldrev` | кровать → 16 | Кровать ГМ 8421 |
| `kushetkahome` | кресло → 4 | Кресло ТЕDDY |
| `matras` | матрас → 24 | Беспружинный матрас Action Classic 120 x 200 |
| `mebelblizko` | диван → 20 | Диван-кровать SADETTA SB3 Nordic 1 ivory |
| `mebio` | диван → 5 | Угловой диван Челси 2 коричневый |
| `mersi` | диван → 1 | БелВисконти Угловой Диван Лика-1 |
| `mismebel` | кровать → 3 | Кровать SIGNAL ASPEN Velvet Bluvel 52 античный розовый/дуб 90/20 |
| `molodechnomebel` | стол → 24 | Стол обеденный Медео ММ-313-11 |
| `mystar` | кровать → 13 | Кровать 1600 "Грейсон" ИВ-127.03.00 |
| `pinskdrev` | диван → 24 | Угловой диван «Куби А» (2ML.6MR) - Только онлайн, 18 группа, тик-так |
| `vsedivany` | диван → 1999 | Диван Федеро 1-2 угловой 238 см бежевый |
| `zmfshop` | кровать → 8 | Кровать «Николь» (сп.место 160х200см., ПБ) |

### games · 10 из 11

| ID | Запрос и результат | Пример |
|---|---|---|
| `4play` | playstation → 4 | Sony PlayStation 5 DualSense White |
| `7meeples` | котята → ConnectionError | — |
| `belconsole` | playstation → 5 | Игровая приставка Sony PlayStation 5 Slim Digital |
| `digitalhouse` | xbox → 5 | METRO 2039 Deluxe Edition для Xbox Series X/S |
| `gamepark` | playstation → 12 | LEGO 72306 Sony PlayStation 1 |
| `gamestore` | playstation → 81 | Sony PlayStation 5 PRO (2 ревизия) + GTA 6 (PS5) |
| `hobbygames` | Манчкин → 20 | Манчкин |
| `igromaster` | монополия → 10 | Hasbro Монополия классическая новая G0009R101 |
| `magicgames` | PS5 → 16 | Hollow Knight: Silksong (PS5) |
| `mydevice` | playstation → 15 | PlayStation 5 Pro + дисковод |
| `znaemigraem` | игра → 60 | Сырные мышки (игра-головоломка) |

### general_stores · 14 из 18

| ID | Запрос и результат | Пример |
|---|---|---|
| `1k` | samsung → 20 | Samsung Galaxy S25 Ultra SM-S938B 12/256GB (черный титан) |
| `21vek` | samsung → 60 | Смартфон Samsung Galaxy S26 12GB/256GB (черный) |
| `24shop` | iphone → 19 | Телефон Apple iPhone 17 Pro Max 256GB (серебристый) |
| `5element` | samsung → 20 | SAMSUNG Смартфон Samsung Galaxy A17 8GB/256GB (SM-A175FZAOCAU) серый |
| `ashop` | маска → ConnectTimeout, фен → ConnectTimeout | — |
| `deal` | iphone → 36 | Оснастка для телефонного бампера iPhone 6P |
| `ichiba` | платье → 1 | Шёлковая рубашка-платье L.G.B. (Le Grand Bleu) |
| `kramba` | кресло → 1 | Диван Айпетри Люкс 388 см с креслом-реклайнером |
| `multimart` | iphone → 2 | Чехол для телефона Baseus ARCX000002 для Apple iPhone 13 (прозрачный) |
| `naskidke` | Bosch → 0, Samsung → 21 | Пылесос Samsung VC20M255AWB |
| `onliner` | samsung → 10 | Телефон Samsung Galaxy S26 Ultra SM-S948B 12GB/256GB (черный) |
| `oz` | Пушкин → 4 | А. С. Пушкин. Собрание сочинений. Золотой том |
| `ozon` | samsung → HTTPError403 | — |
| `prozakaz` | Samsung → 50 | Кондиционер Samsung AR09TXHQASINUA |
| `rtk` | Samsung → 20 | Чехол Samsung Чехол-накладка Kindsuit Case Samsung Galaxy S25 Ultra, серый (EF-VS938PJEGRU) |
| `shopby` | samsung → 17 | Телефон Samsung Galaxy S25 Ultra SM-S938N 12GB/1TB (синий титан) |
| `silaby` | samsung → ValueError, iphone → ValueError | — |
| `wildberries` | samsung → FileNotFoundError | — |

### jewelry_and_watches · 11 из 11

| ID | Запрос и результат | Пример |
|---|---|---|
| `beluvelirtorg` | кольцо → 500 | кольцо обруч. артикул: С08800226773 |
| `goldkapriz` | кольцо → 39 | Кольцо с изумрудом и бриллиантами |
| `luch` | механика → 8 | Часы Ретро Механика - 77390269 |
| `oro` | кольцо → 30 | Кольцо "Sevilla" с турмалином и бриллиантами из белого золота 585 пробы |
| `septaria` | кольцо → 24 | Кольцо с бирюзой |
| `slavia` | кольцо → 30 | Золотое кольцо с бриллиантом |
| `stylegold` | кольцо → 200 | Кольцо с россыпью камней к108 |
| `swisstime` | tissot → 20 | Tissot Tradition |
| `tempus` | casio → 63 | Casio EFR-S108D-1A |
| `time` | casio → 24 | Наручные часы  Casio / GA-010-1A1DR |
| `timy` | casio → ConnectionError, orient → 20 | Orient Chrono RA-TX0302S |

### kids · 12 из 12

| ID | Запрос и результат | Пример |
|---|---|---|
| `7d` | Cybex → 34 | Автокресло детское Cybex Cloud T I-Size Jewels of Nature |
| `alltoys` | lego → 10 | Детский игровой конструктор Lego Minecraft \ Лего Майнкрафт "Дом-свинья" 21170 |
| `babylux` | cybex → 52 | Прогулочная коляска Cybex Beezy 2026 NEW |
| `detmir` | lego → 25 | Конструктор LEGO DC Super Heroes 76332 Супер герои |
| `ergonomic` | кресло → 9 | Детское автокресло BubaGO Aspid (серый) |
| `isu` | игра → 50 | Подушка балансировочная массажная - ЛАС ИГРАС 739943 |
| `mamashop` | крем → ReadTimeout, шампунь → 19 | KERASYS HAIR CLINIC шампунь для волос бессульфатный "Шелк и сияние", 400 мл |
| `mirdetstva` | кукла → 29 | Интерактивная кукла Baby Alive "Танцующая малышка", e0609 Hasbro |
| `towntoys` | lego → 14 | Конструктор для девочек  "Макси" - "Весёлая принцесса" (50 элементов) (в коробке). Совместим с Лего Дупло (LEGO Duplo). Полесье. Арт. 77714 |
| `vipbaby` | relax → 2 | Стульчик для кормления с качелей Relax Ivory с яркой дугой |
| `vovka` | игра → 6 | Настольная карточная игра "Мафия. Одним меньше" арт. BT2310620(0134R-26) |
| `zhuzhu` | коляска → 12 | Прогулочная коляска Pituso Pera карбоновая рама |

### medical_equipment · 8 из 8

| ID | Запрос и результат | Пример |
|---|---|---|
| `beurerbelarus` | BM → 20 | Тонометр плечевой Beurer BM 23 |
| `bymed` | mobilerapid → 1 | Тонометр автоматический PIC Solution mobileRAPID |
| `da` | тонометр → 20 | Манжета для тонометров на запястье Omron/Омрон RS7 Assembly Cuff, 13,50 - 21,50 см. |
| `diamedicamed` | клей → 1 | Кожный клей медицинский хирургический Dermabond (объём 0,5 мл) |
| `medprostor` | тонометр → 18 | Тонометр Prolife PX7 Premium (BP168A) с Bluetooth |
| `medtehnika` | галоингалятор → 2 | Галоингалятор сухой солевой аэрозольтерапии индивидуальный настольный Гиса-01 |
| `medtehno` | тонометр → 1 | Тонометр механический Microlife AG1-30 |
| `tonometr` | omron → 7 | ТОНОМЕТР OMRON M2 Basic [HEM-7121-ALRU] |

### music_and_audio · 17 из 18

| ID | Запрос и результат | Пример |
|---|---|---|
| `artshop` | гитара → 18 | Гитара Yamaha С40 |
| `audiohifi` | denon → 0, Focal → 24 | Focal Access 130 AC |
| `audioshop` | kef → 15 | KEF Ci100.2QR |
| `crazysound` | jbl → 3 | Ремень для гитары Armadil X-301 JBL |
| `globalsound` | yamaha → 30 | Yamaha C40 |
| `guitarcity` | yamaha → 5 | Блок питания Yamaha PA-3C |
| `hifi` | yamaha → 16 | Наушники Yamaha YH-5000SE |
| `klavisha` | yamaha → 7 | Синтезатор Yamaha PSR-SX600 |
| `musicmarket` | yamaha → HTTPError403 | — |
| `musicpro` | yamaha → 16 | Yamaha FG800NT Гитара акустическая |
| `musicshop` | Yamaha → 20 | Yamaha PA-300 C |
| `muz` | yamaha → 24 | Yamaha полироль  Yamaha SILVER POLISH |
| `muzforte` | yamaha → 8 | Электроакустическая гитара Yamaha FGX-800CBL |
| `muzshop` | yamaha → 3 | Гитара классическая C40 Yamaha |
| `muzzone` | yamaha → 20 | Скрипка Yamaha V5SA 3/4 |
| `piano` | yamaha → 200 | YAMAHA PACIFICA 012 WH |
| `pult` | yamaha → 15 | Усилитель интегрированный Yamaha A-S501 Black |
| `sound` | кабель → 48 | Акустический кабель Van Den Hul Skyline Hybrid, в нарезку |

### photo_and_video · 7 из 8

| ID | Запрос и результат | Пример |
|---|---|---|
| `fotera` | Canon EOS → 42 | Видеокамера Canon EOS C70 |
| `fotomagazin` | canon → 28 | Фотоаппарат зеркальный Canon EOS 2000D Kit 18-55 III |
| `fotomix` | canon → ReadTimeout | — |
| `fotosale` | canon → 6 | Вспышка накамерная Godox ThinkLite TT350C TTL для Canon |
| `interfoto` | canon → 19 | Видеокамера Canon EOS C80 |
| `optizona` | canon → 30 | Т-кольцо Sky-Watcher для камер Canon M48 |
| `sigmafoto` | sigma → 16 | SIGMA MOUNT CONVERTER MC-11 |
| `technix` | canon → 29 | Fujimi FJAR-EOSNEXAP переходник с Canon EOS на E SONY NEX c диафрагмой |
