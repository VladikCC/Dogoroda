# Проверка магазинов Dogoroda

Проверка проведена 3 декабря 2026 года. Из 123 указанных адресов подключены 88. Для каждого подключённого магазина два разных запроса вернули хотя бы одну карточку с названием, положительной ценой в BYN и ссылкой. Изображение сохраняется, если магазин отдаёт его в доступных данных.

Количество в таблице показывает, сколько результатов вернул парсер по контрольному запросу после фильтрации Dogoroda. Цена приведена на момент проверки. Поиск зависит от того, какую часть выдачи возвращает источник.

- Cooler.by проверен по готовым игровым сборкам. В выдачу попадают сборки с полной ценой всех комплектующих.
- DigitalHouse отдаёт до пяти товарных подсказок на запрос. 600.by и Market Life проверяют до 12 найденных страниц товаров. У Market Life сохраняется доступная цена одним платежом.
- E‑Brest и MirPK отвечают по HTTP. У E‑Brest в проверенных карточках вместо фото товара была заглушка, поэтому поле изображения остаётся пустым.
- Brestonline.by перенаправляет на b-on.by. BORK отдаёт поиск через API магазина. Некоторые его карточки могут потребовать доступ, даже когда цена доступна в выдаче.

## Подключённые магазины

| Магазин | ID в Dogoroda | Первый запрос · товаров | Второй запрос · товаров | Пример цены |
|---|---|---|---|---|
| ultra.by | `ultra` | iphone · 20 | Смартфон Apple iPhone 15 128GB (голубой) · 1 | [Смартфон Apple iPhone 15 128GB (черный)](<https://ultra.by/products/apple-iphone-15-128gb-chernyi/>) — 2414 BYN |
| holodilnik.by | `holodilnik` | ATLANT · 20 | Торговый холодильник Atlant ХТ 1002 · 1 | [Торговый холодильник Atlant ХТ-1006-024](<https://holodilnik.by/torgovye/atlant-kht-1006-024>) — 2514 BYN |
| ram.by | `ram` | ryzen · 40 | Core i5 · 42 | [Компьютер игровой RAMBY Storm на базе процессора AMD Ryzen 5 7600X](<https://ram.by/kompjuter-igrovoj-ramby-storm-na-baze-processora-amd-ryzen-5-7600x-4.html>) — 6147.83 BYN |
| 24shop.by | `24shop` | iphone · 20 | Телефон Apple iPhone 17 Pro 256GB (глубокий синий) · 2 | [Телефон Apple iPhone 17 Pro Max 256GB (серебристый)](<https://24shop.by/catalog/mobilnye-telefony/telefon-apple-iphone-17-pro-max-256gb-serebristyy/>) — 5356.00 BYN |
| technobar.by | `technobar` | iphone · 6 | Apple iPhone 16 · 1 | [Apple iPhone 15](<https://technobar.by/products/17291-apple-iphone-15>) — 3490 BYN |
| mi.by | `mi` | xiaomi · 12 | Смартфон Xiaomi 18 Pro · 2 | [Смартфон Xiaomi 18 Pro Max](<https://mi.by/catalog/smartfony/xiaomi/smartfon_xiaomi_18_pro_max/>) — 5999 BYN |
| mobistore.by | `mobistore` | iphone · 20 | Apple iPhone 18 Pro Max eSim 1TB · 1 | [Apple iPhone 18 Pro Max eSim 2TB](<https://mobistore.by/apple-iphone-18-pro-max-esim-2tb>) — 8440.00 BYN |
| texnomir.by | `texnomir` | iphone · 48 | Apple iPhone 13 512GB (синий) · 1 | [Apple iPhone 13 128GB (красный)](<https://texnomir.by/apple-iphone-13-128gb-krasnyj.html>) — 1850.00 BYN |
| by-store.by | `bystore` | iphone · 11 | Apple iPhone 17 Pro Max 256GB оранжевый eSIM · 1 | [Apple iPhone Duo 256GB Ночное небо](<https://by-store.by/catalog/mobilnie-telephony/apple/iphone-duo/apple-iphone-duo/?oid=13315>) — 7999 BYN |
| i-store.by | `istore` | iphone · 20 | IPHONE AIR TRANSPARENT · 3 | [(RE)CLEAR CASE FOR IPHONE AIR TRANSPARENT, чехол защитн.для iPhone Air](<https://i-store.by/catalog/accessories/accessories-for-iphone/cases-for-iphone/-re-clear-case-for-iphone-air-transparent-chekhol-zashchitn-dlya-iphone-air/>) — 229 BYN |
| theapple.by | `theapple` | iphone · 48 | Смартфон Apple iPhone 16 128GB (бирюзовый) · 2 | [Смартфон Apple iPhone 16 128GB (белый)](<https://theapple.by/iphone/iphone-16/smartfon-apple-iphone-16-128gb-belyj/>) — 2280 BYN |
| toptech.by | `toptech` | Xiaomi · 24 | Samsung · 24 | [Xiaomi 15 12/256 международная версия (Белый)](<https://toptech.by/product/xiaomi-15-12-256-gb-white>) — 1940 BYN |
| shop.a1.by | `a1` | iphone · 20 | Samsung · 20 | [Смартфон Apple iPhone 17 256GB белый](<https://shop.a1.by/catalog/p/phones/smartphones/apple_iphone_17_256_white_1028205>) — 3399.00 BYN |
| reton.by | `reton` | ryzen · 7 | Процессор AMD Ryzen 5 8600G (BOX) · 1 | [Мини-ПК Ninkear M6 (AMD Ryzen 3 4300U, 8GB/256GB)](<https://reton.by/catalog/kompyutery-i-seti/noutbuki-kompyutery-monitory/mini-pk-i-odnoplatnye-kompyute/mini-pk-i-odnoplatnye-kompyute-2055367222/>) — 1201 BYN |
| my-store.by | `mystore` | iphone · 15 | iPhone 18 Pro Max · 2 | [iPhone Duo](<https://my-store.by/index.php/product/iphone-duo/>) — 8052 BYN |
| cooler.by | `cooler` | Компьютер · 3 | Carbide · 1 | [Компьютер игровой Carbide](<https://cooler.by/kompjuter/igrovoy-carbide>) — 13779.16 BYN |
| 4play.by | `4play` | playstation · 4 | Sony PlayStation 5 DualSense Ice · 1 | [Sony PlayStation 5 DualSense White](<https://4play.by/catalog/dzhoystiki-geympady/sony-playstation-5-dualsense-white/>) — 359 BYN |
| uni.by | `uni` | ryzen · 20 | Процессор AMD Ryzen 5 3400G · 1 | [Процессор AMD Ryzen 7 3700X](<https://uni.by/shop/w/Item/amd_ryzen_7_3700x/>) — 587.54 BYN |
| kseon.by | `kseon` | ASUS · 20 | ноутбук · 6 | [Блок питания ASUS ROG Loki SFX-L 850W Platinum ROG-LOKI-850P-SFX-LGAMING](<https://kseon.by/catalog/kompyutery_i_seti/komplektuyushchie/bloki_pitaniya/blok_pitaniya_asus_rog_loki_sfx_l_850w_platinum_rog_loki_850p_sfx_lgaming/>) — 1112.35 BYN |
| e2.by | `e2` | Ryzen · 21 | Asus · 13 | [Процессор AMD Ryzen 5 7600](<https://e2.by/product/processor-amd-ryzen-5-7600>) — 622.18 BYN |
| mmg.by | `mmg` | bosch · 30 | Аккумуляторы и зарядные устройства для инструмента Аккумулятор Bosch GBA 12В (12В/3 Ah) · 1 | [Аккумуляторы и зарядные устройства для инструмента Аккумулятор Bosch GBA 18В 1600A001Z9 (18В/5 Ah)](<https://mmg.by/catalog/288699>) — 263.13 BYN |
| x-core.by | `xcore` | ryzen · 24 | Процессор AMD Ryzen 5 5500 · 19 | [Процессор AMD Ryzen 5 3600](<https://x-core.by/catalog/komplektuyushchie_dlya_kompyuterov/protsessory/protsessor_amd_ryzen_5_3600>) — 294.90 BYN |
| itmarket.by | `itmarket` | ASUS · 10 | Kingston · 12 | [Адаптер Bluetooth Asus USB-BT400](<https://itmarket.by/catalog/bluetooth-adaptery/56631/>) — 36.30 BYN |
| nbparts.by | `nbparts` | lenovo · 20 | Lenovo A5000. Тач скрин 7", Black · 1 | [Lenovo A2107/A2207. Тач скрин 7", Black MCF-070-0388-V7.0](<https://nbparts.by/katalog/komplektuyushhie-dlya-planshetov-navigatorov/tachskrin-dlya-plansheta/tachskrin-dlya-plansheta-lenovo/lenovo_a2107_a2207_tach_skrin_7_black>) — 69.44 BYN |
| pcmarket.by | `pcmarket` | ryzen · 40 | Ryzen 5 5600G · 9 | [Компьютер AMD Ryzen 5 5600G ( 1N2037 )](<https://pcmarket.by/products/kompyuter-amd-ryzen-5-5600g-1n2037>) — 2295.00 BYN |
| server.by | `server` | ryzen · 15 | Процессор AMD Ryzen 7 3700X · 1 | [Процессор AMD Ryzen 3 3200G](<https://server.by/komplektuyuschie/cpu/7631-amd-ryzen-3-3200g>) — 154.54 BYN |
| belm.by | `belm` | ноутбук · 10 | Gigabyte · 2 | [Игровой ноутбук Gigabyte Gaming A16 GA63H 3VHK3KZ893SD](<https://belm.by/product/igrovoj-noutbuk-gigabyte-gaming-a16-ga63h-3vhk3kz893sd23>) — 4544.00 BYN |
| tehnobars.by | `tehnobars` | ippon · 30 | IPPON Innova TBE 1000 2050426 · 1 | [IPPON Innova TBE 2000 2050430](<https://tehnobars.by/catalog/ibp-i-stabilizatory/istochniki-bespereboynogo-pitaniya/T0922709/>) — 1557.91 BYN |
| impulsetrade.by | `impulsetrade` | Ryzen · 13 | Asus · 8 | [Процессор AMD Ryzen 9 9950X](<https://impulsetrade.by/product/processor-amd-ryzen-9-9950x>) — 1690 BYN |
| 220v.by | `220v` | IRSe · 2 | LWR98165NXE · 1 | [IRSe 1784-PB](<https://220v.by/product/irse-1784-pb-liebherr-vstraivaemyj-holodilnik/>) — 4230 BYN |
| techno.by | `techno` | TECHNO · 24 | холодильник · 20 | [Холодильник TECHNO FF2-55N](<https://techno.by/product/techno-ff2-55n-bi-iv/>) — 2735.00 BYN |
| newton.by | `newton` | samsung · 30 | Bosch · 20 | [Стиральная машина Samsung WW70AG6S23ATLP](<https://newton.by/stiralnye-mashiny/samsung_ww70ag6s23atlp/>) — 1438.58 BYN |
| eurotechnika.by | `eurotechnika` | bosch · 24 | Индукционная панель Bosch PIB375FB1E · 1 | [Индукционная панель Bosch PIF673FB1E](<https://eurotechnika.by/catalog/4206/>) — 2849.05 BYN |
| masterdom.by | `masterdom` | bosch · 20 | Холодильник Bosch Serie 4 KGN39VLEB · 1 | [Встраиваемая посудомоечная машина Bosch Serie 2 SMV25EX02E](<https://masterdom.by/posudomoechnye_mashiny/vstraivaemaya-posudomoechnaya-mashina-bosch-smv25ex02e/>) — 1315.15 BYN |
| gefest-shop.by | `gefestshop` | 6100 · 42 | 6500 · 12 | [Газовая плита ПГ 6100-01](<https://gefest-shop.by/pg_6100-01>) — 850.92 BYN |
| 310.by | `310` | Mitsubishi · 2 | Lossnay · 2 | [Проветриватель Mitsubishi Electric Lossnay VL-100EU-E](<https://310.by/provetrivatel-mitsubishi-electric-lossnay-vl-100eu-e.html>) — 1999.00 BYN |
| a-shop.by | `ashop` | маска · 7 | блендер · 1 | [Маска для снорклинга с креплением для камеры](<https://a-shop.by/katalog/turizm-i-otdyih/maska-dlya-snorklinga-s-krepleniem-dlya-kameryi>) — 71.96 BYN |
| akro.by | `akro` | akpo · 100 | Вытяжка AKPO Classic 50 WK-4 ECO (белая) white · 1 | [Вытяжка AKPO Classic 60 WK-4 ECO (белая) white](<https://akro.by/vytyajka-kuhonnaya-akro-akpo-classic-60-wk-4-eco-belaya-white>) — 409.2 BYN |
| time-shop.by | `timeshop` | Samsung · 50 | Bosch · 50 | [Саундбар Samsung HW-B450](<https://time-shop.by/soundbar/samsung/samshwb450>) — 1277.49 BYN |
| gamepark.by | `gamepark` | playstation · 12 | Игровая приставка Sony PlayStation 5 PRO (2 ревизия, без дисковода, 2 геймпада) · 1 | [Игровая приставка Sony PlayStation 5 PRO (2 ревизия) (с дисководом)](<https://gamepark.by/shop/konsoli/sony-playstation/ps5/ps5-accessories/igrovaja-pristavka-sony-playstation-5-pro-2-revizija-s-diskovodom/>) — 6059.00 BYN |
| digitalhouse.by | `digitalhouse` | xbox · 5 | PlayStation · 5 | [Robux Roblox на Xbox Series X/S](<https://digitalhouse.by/karty-oplaty-xbox-series-x-s/robux-roblox-na-xbox-series-x-s>) — 65 BYN |
| mydevice.by | `mydevice` | playstation · 15 | Xbox · 12 | [PlayStation 5 Pro + дисковод](<https://mydevice.by/pristavki/sony-playstations/console-sony-playstation-5/playstation-5-pro-plus-disc-drive>) — 5949.00 BYN |
| fotomagazin.by | `fotomagazin` | canon · 28 | Sony · 26 | [Фотоаппарат беззеркальный Canon EOS R50 V Kit 14-30 IS STM PZ Черный](<https://fotomagazin.by/fotoapparat-bezzerkalnyiy-canon-eos-r50-v-kit-14-30-is-stm>) — 2071.99 BYN |
| technix.by | `technix` | canon · 29 | Sony · 29 | [Fujimi FJAR-EOSNEXAP переходник с Canon EOS на E SONY NEX c диафрагмой](<https://technix.by/aksessuary/fujimi-fjar-eosnexap>) — 170.00 BYN |
| fotera.by | `fotera` | Canon EOS · 41 | Sony Alpha · 1 | [Видеокамера Canon EOS C70](<https://fotera.by/VIDEOKAMERY/canon9/Canon-EOS-C70/>) — 9200.00 BYN |
| hi-fi.by | `hifi` | yamaha · 16 | Yamaha A-S · 15 | [Наушники Yamaha YH-5000SE](<https://hi-fi.by/product/headphones/naushniki-yamaha-yh-5000se/>) — 20800.00 BYN |
| pult.by | `pult` | yamaha · 15 | Denon · 18 | [Усилитель интегрированный Yamaha A-S501 Black](<https://pult.by/catalog/usiliteli/usiliteli-integrirovannye/usilitel-integrirovannyy-yamaha-a-s501/?oid=11198>) — 2300 BYN |
| 3db.by | `3db` | Bambu · 17 | Creality · 19 | [Пластик PETG Basic (без катушки) Bambu lab 1.75 мм 1кг, черный (30105)](<https://3db.by/product/plastik-petg-basic-bez-katushki-bambu-lab-1-75-mm-1kg-otrazhayushhij-sinij-30603-kopirovat/>) — 40 BYN |
| mobistock.by | `mobistock` | iphone · 15 | Apple iPhone 13 Pro 128GB Sierra Blue, Model A2638, Не Китайский Реф! · 1 | [Apple iPhone 11 Pro Max 512GB Midnight Green, Model A2218, Не Реф!](<https://mobistock.by/apple-iphone-11-pro-max-512gb-midnight-green-model-a2218-ne-ref>) — 585.00 BYN |
| vtitechno.by | `vtitechno` | dexp · 16 | Атлант · 6 | [Аэрогриль DEXP DAF-1807](<https://vtitechno.by/aerogril-dexp-daf-1807-23499/>) — 95.00 BYN |
| ucenenka.by | `ucenenka` | Bosch · 7 | Samsung · 4 | [Индукционная панель Bosch PXY675DC1E](<https://ucenenka.by/index.php?route=product%2Fproduct&path=153_155_90_92&product_id=5973>) — 2180.00 BYN |
| на-скидке.бел | `naskidke` | Bosch · 3 | Samsung · 19 | [Вертикальный пылесос Bosch BBH3ZOO25](<https://на-скидке.бел/лот/вертикальный-пылесос-bosch-bbh3zoo25.html>) — 599 BYN |
| t-tech.by | `ttech` | samsung · 2 | Робот-пылесос Б/У Samsung VR20M7070 · 1 | [Ноутбук Б/У Samsung RV515](<https://t-tech.by/katalog-tovarov/bu-noutbuki/vse-noutbuki/noutbuk-b-u-samsung-rv515.html>) — 200.00 BYN |
| www.mypc.by | `mypc` | ASUS · 20 | Wi-Fi система ASUS ZenWiFi BT10 2xAP (2 шт., белый) · 1 | [Материнская плата ASUS B850 Max Gaming WiFi](<https://www.mypc.by/catalog/materinskie-platy/materinskie-platy-asus-b850-max-gaming-wifi/>) — 873.81 BYN |
| www.4pc.by | `4pc` | ryzen · 20 | Core i5 · 20 | [Компьютер для игр и стрима на базе AMD Ryzen 7 9700X и GeForce RTX 5060 8Gb](<https://www.4pc.by/computers/8810.html>) — 8085 BYN |
| market.life.by | `life` | iPhone 16 · 9 | Samsung Galaxy · 12 | [Смартфон Apple iPhone 16 128GB чёрный](<https://market.life.by/catalog/smartphones/apple-iphone-16-128gb-black>) — 2898.00 BYN |
| dogmacomp.by | `dogmacomp` | ryzen · 10 | БУ Компьютер RYZEN 3 1200/8Gb/240Gb/RX570 8Gb/600W · 1 | [Процессор AMD Ryzen 3 3200G](<https://dogmacomp.by/product/protsessor-amd-ryzen-3-3200g-47915>) — 190.00 BYN |
| 224.by | `224` | ryzen · 24 | Процессор AMD Ryzen 5 5600 · 3 | [Процессор AMD Ryzen 9 9900X3D](<https://224.by/catalog/kompyutery-i-seti/komplektuyushchie/processory/amd-ryzen-9-9900x3d/>) — 1977 BYN |
| ladybug.by | `ladybug` | ryzen · 12 | Процессор AMD Ryzen 5 4500 · 1 | [Процессор AMD Ryzen 3 3200G](<https://ladybug.by/processory/processor_amd_ryzen_3_3200g>) — 177 BYN |
| 600.by | `600` | Jura · 5 | DeLonghi · 2 | [Кофемашина JURA ENA 5 б/у](<https://600.by/jura-ena-5.html>) — 1300.00 BYN |
| www.miramax.by | `miramax` | xiaomi · 19 | Очиститель воздуха Xiaomi Mi Smart Air Purifier 4 Lite, белый CN · 2 | [Фильтр Xiaomi Mijia (AFEP7TFM25) для очистителя воздуха Xiaomi Air Purifier 5 (AC-M25-SC), белый (46304)](<https://www.miramax.by/catalog/appliance/aksessuary-i-soputstvuyuschie-tovary/climate_acs/filtr-xiaomi-mijia-afep7tfm25-dlya-ochistitelya-vozdukha-xia/>) — 576 BYN |
| www.tecno.by | `tecno` | Bosch · 50 | Samsung · 50 | [Мясорубка Bosch MFW67440](<https://www.tecno.by/meatgrinder/bosch/mfw67440>) — 668.78 BYN |
| www.teono.by | `teono` | Samsung · 50 | Bosch · 50 | [Саундбар Samsung HW-B650F](<https://www.teono.by/soundbar/samsung/hwb650f>) — 769.7 BYN |
| www.magicgames.by | `magicgames` | PS5 · 16 | Геймпад DualSense (PS5) 007 First Light · 1 | [Terminator: Resistance Enhanced (PS5)](<https://www.magicgames.by/product/terminator-resistance-enhanced-ps5/>) — 95.00 BYN |
| 4mobile.by | `4mobile` | xiaomi · 16 | Xiaomi Зубная нить D1, 50 штук, фиолетовый · 1 | [Xiaomi Термокружка-термос Moka S-U45CW, серый](<https://4mobile.by/product/2200000653185.html>) — 85.00 BYN |
| dns-shop.by | `dns` | iphone · 20 | Samsung Galaxy · 20 | [6.1" Смартфон Apple iPhone 15 128 ГБ черный](<https://dns-shop.by/ru/product/00eb38374882ed20/61-smartfon-apple-iphone-15-128-gb-cernyj/>) — 2257.90 BYN |
| amd.by | `amd` | iphone · 20 | Ryzen · 20 | [Защитное стекло Spigen Optik.Tr ”Ez Fit” Camera Protector 2шт для iPhone 14 / 14 Plus / 15 / 15 Plus Purple](<https://www.amd.by/zaschitnye-plenki-i-stekla/spigen-optik-tr-ez-fit-camera-protector-2sht-dlya-iphone-14--14-plus--15--15-plus-purple/>) — 67.12 BYN |
| rulez.by | `rulez` | iphone · 17 | Samsung · 20 | [Телефон Apple iPhone 17 Pro 256GB (серебристый)](<https://rulez.by/product/apple-iphone-17-pro-256gb-serebristyy/>) — 4734.98 BYN |
| oma.by | `oma` | кабель · 20 | краска · 24 | [Кабель ВВГ-Пнг(А)-LS 3х2,5(ож)-0,66 (чёрный)](<https://www.oma.by/kabel-vvg-png-a-ls-3kh2-5-ozh-0-66-chyernyy-2-461662-p>) — 4.47 BYN |
| i-gadget.by | `igadget` | iphone · 48 | Apple iPhone 17 Pro Max 1Tb Deep Blue · 1 | [Apple iPhone 17 Pro Max 1Tb Cosmic Orange](<https://i-gadget.by/kupit-telefon-apple-iphone-17-pro-max-1tb-cosmic-orange/>) — 4910 BYN |
| netbox.by | `netbox` | iphone · 21 | Xiaomi · 24 | [Пленка для телефона Anker iPhone 15](<https://netbox.by/gadzhety-i-aksessuary/raznoe/anker-iphone-15/>) — 8.00 BYN |
| tehno-zorka.by | `tehnozorka` | Samsung · 11 | iPhone · 15 | [Смартфон Samsung Galaxy A56 8GB/256GB (серый)](<https://tehno-zorka.by/product/smartfon-samsung-galaxy-a56-8gb-256gb-seryj/>) — 2549.00 BYN |
| btbu.by | `btbu` | bosch · 21 | Bosch WFC 1600 · 2 | [Bosch WFC 1600](<https://btbu.by/stiralnye-mashiny/stiralnye-mashiny-bosch/bosch-wfc-1600/>) — 380 BYN |
| strelaonline.by | `strelaonline` | iphone · 20 | Телефон Apple iPhone 15 128GB воcстановленный by ELNU, грейд A (черный) · 16 | [Телефон Apple iPhone 15 128GB воcстановленный by ELNU, грейд A (зеленый)](<https://strelaonline.by/catalog/mobilnye-telefony/telefon-apple-iphone-15-128gb-vocstanovlennyy-by-elnu-greyd-a-zelenyy/>) — 1899 BYN |
| 100nout.by | `100nout` | Lenovo · 15 | Dell · 15 | [Моноблок Lenovo IdeaCentre AIO 27ARR9 F0HQ005NRU (FHD IPS/Ryzen 5 7535HS/Radeon 660M/16GB/SSD 512GB)](<https://100nout.by/product/monoblok-lenovo-ideacentre-aio-27arr9-f0hq005nru-fhd-ipsryzen-5-7535hsradeon-660m16gbssd-512gb/>) — 2990 BYN |
| multimart.by | `multimart` | iphone · 1 | Samsung · 60 | [Чехол для телефона Baseus ARCX000002 для Apple iPhone 13 (прозрачный)](<https://multimart.by/catalog/chekhly-979/chekhol-dlya-telefona-baseus-arcx000002-dlya-apple-iphone-13-prozrachnyj-433273/>) — 24.00 BYN |
| asus-shop.by | `asusshop` | ROG Strix · 22 | Vivobook · 15 | [Asus ROG Strix B860-F Gaming WiFi](<https://asus-shop.by/asus-rog-strix-b860-f-gaming-wifi.html>) — 1144 BYN |
| techshop.by | `techshop` | Холодильник · 10 | ASUS · 12 | [Холодильник LG GA-B419SQGL](<https://techshop.by/catalog/holodilniki/000009811707>) — 1680.00 BYN |
| mirpk.by | `mirpk` | G.Skill · 32 | DDR IV 16Gb KiTof2 PC-32000 4000MHz G.Skill Trident Z RGB (F4-4000C18D-16GTZRB) CL18 · 1 | [DDR IV 16Gb KiTof2 PC-25600 3200MHz G.Skill Trident Z NEO (F4-3200C16D-16GTZN) CL16](<http://mirpk.by/kompjuternie-komplektujushhie/operativnaja-pamjat/ddr-iv-16gb-kitof2-pc-25600-3200mhz-g-skill-trident-z-neo-f4-3200c16d-16gtzn-cl16>) — 611.85 BYN |
| e-brest.by | `ebrest` | canon · 7 | картридж · 15 | [Картридж Hi-Black (HB-FX-10/9/Q2612A) для Canon i-SENSYS MF-4018/4120/4140/4150/4270, 2K](<http://www.e-brest.by/katalog/i45912/>) — 23.00 BYN |
| comp1.by | `comp1` | ryzen · 32 | Процессор AMD Ryzen 3 Pro 4355G oem · 1 | [Процессор AMD Ryzen 3 3200G OEM](<https://comp1.by/kompyutery_seti_i_orgtehnika/komplektuyuschie_i_servernye_opcii/processory/processor_amd_ryzen_3_3200g_oem/>) — 167 BYN |
| byki.by | `byki` | HP · 2 | Lenovo · 1 | [Hp 15-bw0xx](<https://byki.by/product/hp-15-bw0xx>) — 540 BYN |
| bork.by | `bork` | V810 · 5 | V852 · 1 | [Автономная станция очистки дома BORK V852](<https://www.bork.by/eShop/Vacuum-Cleaners/v852/>) — 7520 BYN |
| brestonline.by | `brestonline` | Bosch · 24 | Samsung · 24 | [Микроволновая печь Bosch BFL524MS0](<https://b-on.by/p/bosch-bfl524ms0>) — 1402.00 BYN |
| fotomix.by | `fotomix` | canon · 50 | Адаптер Canon Mount Adapter EF-EOS R · 1 | [Canon EOS C80 полнокадровая кинокамера](<https://fotomix.by/canon-eos-c80-polnokadrovaya-kinokamera/>) — 14385.00 BYN |
| radio-market.by | `radiomarket` | кабель · 23 | Кабель-переходник USB-&gt;COM Gembird UAS111 · 1 | [Кабель-адаптер USB-RS232](<https://radio-market.by/145-zaryadnye-ustrojstva-adaptery-usb-power-bank/11614-11614-kabel-adapter-usb-rs232.html>) — 28 BYN |
| mwi.by | `mwi` | bambu · 24 | Creality · 2 | [Набор для лампы Bambu Lab LED Lamp Kit-001](<https://mwi.by/shop/aksessuary/nabory-dlya-sborki-modeley/nabor-led-lamp-kit-001-bambu-lab/>) — 55.00 BYN |
| deal.by | `deal` | iphone · 8 | Оснастка для телефонного бампера iPhone 5/5S · 1 | [Оснастка для телефонного бампера iPhone 6P](<https://deal.by/p24887288-osnastka-dlya-telefonnogo.html>) — 40.50 BYN |

## Остальные адреса

Указано, что наблюдалось во время проверки из среды запуска парсеров.

| Адрес | Результат проверки |
|---|---|
| [techoutlet.by](<https://techoutlet.by/>) | Публичный JSON витрины отдаёт пять позиций. У позиций отсутствуют собственные ссылки, заказы ведут в общий Telegram. |
| [computerby.com](<https://computerby.com/>) | На главной виден каталог и прайс. Нативный поиск, ZIP прайса и проверенные карточки вернули HTTP 403. |
| [pk.by](<https://pk.by/>) | Сервисный центр. Проверенный поиск вернул ту же страницу услуг, товарной выдачи не обнаружено. |
| [multidisk.by](<https://multidisk.by/>) | Главная, поиск и проверенная карточка требуют проверки браузера. |
| [7745.by](<https://7745.by/>) | Проверка браузера и HTTP 403 на проверенных адресах. |
| [nsv.by](<https://nsv.by/>) | Проверка браузера и HTTP 403 на проверенных адресах. |
| [alloplus.by](<https://alloplus.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [mile.by](<https://mile.by/>) | HTTPS вернул HTTP 403. HTTP открыл проверку браузера. |
| [i999.by](<https://i999.by/>) | Витрины семейств доступны. Поисковые параметры возвращают ту же страницу, цену конкретной модели подтвердить не удалось. |
| [zalman.by](<https://zalman.by/>) | HTTPS сбрасывает соединение. HTTP ведёт на служебную страницу Белтелекома. |
| [justa.by](<https://justa.by/>) | Поиск возвращает описания. В двух проверенных карточках нет действующей цены. |
| [imarket.by](<https://imarket.by/>) | Проблема сертификата HTTPS. Другие запросы вернули HTTP 403 или перенаправление на проверку браузера nsv.by. |
| [portative.by](<https://portative.by/>) | Проверка браузера на главной и проверенных вариантах адреса. |
| [mobilestore.by](<https://mobilestore.by/>) | HTTP 404 на главной и проверенных вариантах адреса. |
| [i-tech.by](<https://i-tech.by/>) | DNS для основного адреса и www не разрешился. Связанный сайт x-tech.by предлагает IT-услуги. |
| [inote.by](<https://inote.by/>) | HTTP 403 и сообщение хостинга об отключении аккаунта. |
| [tehnohata.by](<https://tehnohata.by/>) | HTTPS не ответил вовремя. HTTP открыл визитку с сообщением о недоступности сайта. |
| [antamedia.by](<https://antamedia.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [underground.by](<https://underground.by/>) | Истекло время подключения по проверенным адресам. |
| [ittime.by](<https://ittime.by/>) | Сайт услуг по ремонту. Товарный каталог и поиск не обнаружены. |
| [kamo.by](<https://kamo.by/>) | Нативный поиск возвращает объявления с названиями и ссылками. Видимая цена товаров в проверенной выдаче отсутствует. |
| [povorot.by](<https://povorot.by/>) | Соединение с магазином установить не удалось. |
| [premiumtehnika.by](<https://premiumtehnika.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [1kg.by](<https://1kg.by/>) | Ошибка сертификата HTTPS, HTTP 403 и перенаправление на rakurs.by в разных проверках. По реквизитам это другой продавец. |
| [bigi.by](<https://bigi.by/>) | Истекло время подключения по проверенным адресам. |
| [beltehno.by](<https://beltehno.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [dazzle.by](<https://dazzle.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [gamecity.by](<https://gamecity.by/>) | Главная потребовала проверку браузера. Проверенная карточка и альтернативные адреса вернули HTTP 403. |
| [justgame.by](<https://justgame.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [gow.by](<https://gow.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [3d-doma.by](<https://3d-doma.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [amazon-kindle.by](<https://amazon-kindle.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [micromarket.by](<https://micromarket.by/>) | Основной адрес и www не разрешились через DNS в среде проверки. |
| [techno-stock.by](<https://techno-stock.by/>) | Истекло время подключения по проверенным адресам. |
| [migom.by](<https://migom.by/>) | Проблема сертификата HTTPS. HTTP ведёт на 1k.by, который уже подключён. |
