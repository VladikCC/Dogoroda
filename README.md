<table>
<tr>
<td align="center" width="38%">
<img src="frontend/favicon.svg" width="80" alt="">
<h1><strong>buybye</strong></h1>
<em>We wanted B2B, but ended up with BB.</em>
</td>
<td width="62%"><img src="docs/images/buybye.png" width="600" alt="Desktop and mobile search"></td>
</tr>
</table>

<p align="center">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-00897B?style=flat-square">
  <img alt="PostgreSQL 15" src="https://img.shields.io/badge/PostgreSQL-15-4169E1?style=flat-square">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-F5AC42?style=flat-square">
  <img alt="Docker Compose" src="https://img.shields.io/badge/Docker_Compose-2463B5?style=flat-square">
</p>

<p align="center"><strong>English</strong> · <a href="README.ru.md">Русский</a></p>

**buybye compares prices across online stores and marketplaces in Belarus.** Enter a product name once, compare offers in Belarusian rubles (BYN) and open the seller’s page to buy. The interface is available in English, Belarusian and Russian, with light and dark themes.

## Find the right model

Suppose you’re looking for a **Nothing Phone (3a) with 8 GB of RAM and 256 GB of storage**. Start with `nothing phone 3a 8/256`. You can skip the parentheses or spell out the memory as `8 GB / 256 GB`.

| What you want | What to try |
| --- | --- |
| Search a few trusted stores | Open **Stores** and select individual sellers. Click a category again to toggle all its stores. |
| Allow for a spelling mistake | Keep **Fuzzy search** on and lower the similarity threshold. Word order can vary, but digits in model codes still have to match. |
| Narrow down similar models | Include the edition and memory size. Turn off fuzzy search to require consecutive words in the order you typed them. |
| Find accessories | Include the accessory in the query, as in `nothing phone 3a case`. |
| Include second-hand listings | Select **Kufar** and enable **Show used items**. |

### Compare offers

Results appear as stores respond. The progress indicator shows which stores are still being checked. You can sort by price, product name or store. When **Best offer** shows more options, expand the card to compare sellers for that model.

Check the price labels before choosing. A price marked **from** is a starting price, and an item marked **to order** may take longer to arrive. For building materials, check whether the price is per piece, pack or square metre.

> **Missing a product?** Some stores return only the first 50 results. Try a more specific model code or use **Load more** where available. If a store fails to respond, its prices may be missing from the comparison.

## How search works

1. **Choose sources.** The [JavaScript client](frontend/app.js) requests the [store catalog](backend/parsers/catalog.py) from `GET /search/shops`. It runs up to four store searches at once so a slow store doesn’t delay the first results from the others.
2. **Collect offers.** [Nginx](frontend/nginx.conf) forwards `GET /search/` to [FastAPI](backend/main.py). Each store has a dedicated parser. The backend filters the offers, saves product data in PostgreSQL and reports stores that failed or returned limited results.
3. **Compare listings.** After the first round of searches, the client can send the query, offer IDs and revisions to `POST /search/group`. The server checks the saved records and returns groups for the featured cards.

### How we choose a parser

For each store, we check which response already contains the title, price, product URL, photo and availability information. If the results page has everything needed for 50 cards, reading it once saves up to **50 additional product requests**.

| Source | Approach | Why it fits |
| --- | --- | --- |
| [Kufar](backend/parsers/marketplaces/pars_kufar.py) | Paginated JSON from the v2 search API | The parser reads listing fields directly, independently of the page layout. |
| [Medoptica](backend/parsers/medical_equipment/pars_medoptica.py) | HTML results with up to 100 cards per page | Each card includes a purchase button. The parser skips disabled buttons and ignores crossed-out prices. |
| [Ozon](ozon-browser/README.md) | Composer responses in a Chromium session | The helper follows pagination links and removes duplicates by product ID. |
| [Wildberries](wildberries-browser/README.md) | Firefox establishes a session for HTTP searches | The helper reuses the session across queries until it expires or the store rejects it. |

The [store audit](documentations/STORE_AUDIT_2026-12-31.md) records the queries, fields and limits checked for individual sites. It also names the cases where network access prevented a direct speed comparison.

### When do two listings count as the same product?

[Search matching](backend/grouping/search.py) asks whether a listing fits the query. [Grouping](backend/grouping/engine.py) asks whether two sellers offer the same configuration. A search for `nothing phone 3a` can find both 128 GB and 256 GB models. Their prices belong in separate groups.

The engine extracts attributes and model identifiers, then uses a [candidate index](backend/grouping/candidates.py) to narrow the comparisons. A new listing must match every distinct profile in a group. This prevents a listing with missing storage information from connecting two incompatible versions.

## Build and run

Install Docker with Compose v2. The [Compose configuration](docker-compose.yaml) uses host ports `80` for the site, `8000` for the API and `5432` for PostgreSQL.

**1. Configure the database.** From the repository root, create a local configuration file. The command preserves an existing `.env`.

```sh
cp -n .env.example .env
```

Set `POSTGRES_USER`, `POSTGRES_DB` and a unique `POSTGRES_PASSWORD` in `.env`. Use URL-safe characters because Compose inserts these values into the database connection URL.

**2. Build and start the services.**

```sh
docker compose up -d --build
docker compose ps
```

**3. Verify the setup.** Open [buybye](http://localhost) and try a search. The [store catalog](http://localhost/search/shops) should return JSON. To test a single store through Nginx, run the following command.

```sh
curl -G 'http://localhost/search/' --data-urlencode 'query=nothing phone 3a' --data 'shops=kufar'
```

<details>
<summary><strong>Optional setup for Ozon and Wildberries</strong></summary>

Compose mounts the directories containing the Unix sockets. Start the corresponding helper on the host and leave it running while searching these marketplaces.

- [Ozon setup](ozon-browser/README.md) requires Python, Chromium or Chrome, Xvfb and xauth on Linux.
- [Wildberries setup](wildberries-browser/README.md) requires Python and Firefox with WebDriver BiDi support.

Both guides are in Russian. Other stores work independently of these helpers.

</details>

If the catalog fails to load, inspect `docker compose logs backend postgres_db`. Stop the services with `docker compose down`. The named PostgreSQL volume persists across restarts.

## License

[GNU General Public License v3.0](LICENSE) · `GPL-3.0-only`
