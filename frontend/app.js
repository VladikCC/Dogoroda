const $ = selector => document.querySelector(selector);
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

function reveal(element) {
    element.scrollIntoView({ block: 'nearest', behavior: reducedMotion.matches ? 'instant' : 'smooth' });
}

const theme = $('.theme');
const systemTheme = matchMedia('(prefers-color-scheme: dark)');

function applyTheme() {
    const current = localStorage.getItem('theme') || (systemTheme.matches ? 'dark' : 'light');
    document.documentElement.dataset.theme = current;
    theme.setAttribute('aria-pressed', String(current === 'dark'));
}

applyTheme();
systemTheme.addEventListener('change', applyTheme);
theme.addEventListener('click', () => {
    localStorage.setItem('theme', document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
    applyTheme();
});

function setExpanded(trigger, expanded) {
    trigger.setAttribute('aria-expanded', String(expanded));
    const panel = document.getElementById(trigger.getAttribute('aria-controls'));
    panel.inert = !expanded;
    panel.classList.toggle('expanded', expanded);
}

for (const trigger of [$('#shops'), $('#parameters')]) {
    trigger.addEventListener('click', () => {
        setExpanded(trigger, trigger.getAttribute('aria-expanded') !== 'true');
    });
}

const fuzzy = $('[name="fuzzy-search"]');
const similarity = $('#similarity');
fuzzy.addEventListener('change', () => {
    similarity.disabled = !fuzzy.checked;
});

const categories = $('#shop-categories');
const panel = $('#shop-category-panel');
const names = new Map();

function addShop(shop, container) {
    names.set(shop.id, shop.label);
    const label = document.createElement('label');
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.name = 'shops';
    checkbox.value = shop.id;
    checkbox.checked = shop.selected;
    label.append(checkbox, shop.label);
    container.append(label);
}

function addCategory({ id, label, shops }) {
    const list = document.createElement('div');
    list.id = 'shops-' + id;
    list.hidden = true;
    list.role = 'group';
    list.setAttribute('aria-label', label);
    for (const shop of shops) {
        const pinned = ['ozon', 'wildberries', 'kufar'].includes(shop.id);
        if (shop.id === 'kufar') $('.marketplaces label:has(:disabled)')?.remove();
        addShop(shop, pinned ? $('.marketplaces') : list);
    }
    if (!list.childElementCount) return;

    const category = document.createElement('button');
    category.type = 'button';
    category.textContent = label;
    category.setAttribute('aria-controls', list.id);
    category.setAttribute('aria-expanded', 'false');
    category.addEventListener('click', () => {
        if (!list.hidden) {
            const select = Boolean(list.querySelector('input:not(:checked)'));
            for (const input of list.querySelectorAll('input')) input.checked = select;
            return;
        }
        categories.querySelector('[aria-expanded=true]')?.setAttribute('aria-expanded', 'false');
        category.setAttribute('aria-expanded', 'true');
        for (const child of panel.children) child.hidden = child !== list;
        panel.inert = false;
        panel.scrollTop = 0;
        panel.classList.add('expanded');
        if (matchMedia('(max-width: 760px)').matches) {
            reveal(panel);
        }
    });
    categories.append(category);
    panel.append(list);
}

const submit = $('.primary');
const retry = $('#retry');
const catalogStatus = $('#catalog-status');

async function fetchJSON(url, signal) {
    const response = await fetch(url, { signal });
    if (!response.ok) throw new Error('HTTP ' + response.status);
    return response.json();
}

async function loadCatalog() {
    retry.hidden = true;
    catalogStatus.textContent = 'Загрузка магазинов…';
    try {
        const catalog = await fetchJSON('/search/shops');
        if (!catalog.length) throw new Error('Empty catalog');
        for (const category of catalog) addCategory(category);
        catalogStatus.textContent = '';
        submit.disabled = false;
    } catch (error) {
        catalogStatus.textContent = 'Не удалось загрузить список магазинов.';
        retry.hidden = false;
        console.error(error);
    }
}

retry.addEventListener('click', loadCatalog);
loadCatalog();

const results = $('#results');
const offers = $('#offers');
const statusText = $('#loading');
const query = $('#query');

function productCard(item) {
    const card = $('#product').content.firstElementChild.cloneNode(true);
    const image = card.querySelector('img');
    if (item.img) {
        image.onerror = () => image.removeAttribute('src');
        image.src = item.img;
    }
    const link = card.querySelector('a');
    link.textContent = link.title = item.title;
    if (/^(?:https?:)?\/\//i.test(item.url)) link.href = item.url;
    card.querySelector('.shop').textContent = names.get(item.shop) || item.shop;
    card.querySelector('strong').textContent = Number(item.price).toFixed(2) + ' р.';
    return card;
}

// Temporary sample until the API groups offers for the same product.
function sampleVariants(others) {
    const pool = others.slice();
    const count = 1 + Math.floor(Math.random() * Math.min(4, pool.length));
    return Array.from({ length: count }, () => {
        const index = Math.floor(Math.random() * pool.length);
        return pool.splice(index, 1)[0];
    });
}

function addVariants(stack, best, variants) {
    const trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.className = 'more';
    trigger.setAttribute('aria-controls', 'variants');
    trigger.setAttribute('aria-expanded', 'false');
    trigger.append('ещё ' + variants.length + (variants.length === 1 ? ' вариант' : ' варианта'),
        document.createElement('br'), 'нажмите, чтобы посмотреть');
    best.append(trigger);

    const grid = document.createElement('div');
    grid.id = 'variants';
    grid.inert = true;
    grid.append(...variants.map(productCard));
    stack.append(grid);

    let timer;
    function expand(open) {
        clearTimeout(timer);
        setExpanded(trigger, open);
    }
    stack.addEventListener('pointerenter', event => {
        if (event.pointerType === 'mouse') timer = setTimeout(() => expand(true), 380);
    });
    stack.addEventListener('pointerleave', event => {
        if (event.pointerType === 'mouse' && !stack.matches(':focus-within')) expand(false);
    });
    best.addEventListener('click', event => {
        if (event.target.closest('a')) return;
        expand(grid.inert);
        if (!grid.inert) reveal(grid);
    });
    stack.addEventListener('focusout', event => {
        if (!stack.contains(event.relatedTarget)) expand(false);
    });
}

document.addEventListener('click', event => {
    if (!event.target.closest('.stack') && $('.more')) setExpanded($('.more'), false);
});
document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && $('#variants.expanded')) {
        if ($('#variants').contains(document.activeElement)) $('.more').focus();
        setExpanded($('.more'), false);
    }
});

function showResults(items) {
    items.sort((a, b) => a.price - b.price);
    const [first, ...others] = items;
    const stack = document.createElement('div');
    stack.className = 'stack';
    const best = productCard(first);
    stack.append(best);
    if (others.length) addVariants(stack, best, sampleVariants(others));
    const cards = others.map((item, index) => {
        const card = productCard(item);
        card.style.animationDelay = Math.min(index + 1, 12) * 35 + 'ms';
        return card;
    });
    results.replaceChildren(stack, ...cards);
    offers.hidden = false;
}

let currentSearch;
$('form').addEventListener('submit', async event => {
    event.preventDefault();
    query.value = query.value.trim();
    if (!query.reportValidity() || submit.disabled) return;
    if (!similarity.validity.valid) {
        setExpanded($('#parameters'), true);
        similarity.reportValidity();
        return;
    }
    const shops = Array.from(document.querySelectorAll('[name=shops]:checked'), input => input.value);
    currentSearch?.abort();
    results.replaceChildren();
    offers.hidden = true;
    if (!shops.length) {
        setExpanded($('#shops'), true);
        statusText.textContent = 'Выбери хотя бы один магазин.';
        reveal($('#shops'));
        return;
    }

    currentSearch = new AbortController();
    const { signal } = currentSearch;
    const params = new URLSearchParams({
        query: query.value,
        fuzzy_search: fuzzy.checked,
        inaccuracy: fuzzy.checked ? 100 - similarity.valueAsNumber : 10
    });
    const items = [];
    const active = new Set();
    let next = 0;
    let done = 0;
    let failed = 0;

    function updateProgress() {
        statusText.textContent = `Идёт поиск — проверено магазинов: ${done} из ${shops.length}…\n`
            + `Сейчас ищем на ${[...active].join(', ')}. Всего найдено товаров: ${items.length}`;
    }

    // Each response completes one shop. Keep only a few requests in flight.
    async function worker() {
        while (!signal.aborted && next < shops.length) {
            const shop = shops[next++];
            active.add(names.get(shop));
            updateProgress();
            try {
                const data = await fetchJSON('/search/?' + params + '&shops=' + encodeURIComponent(shop), signal);
                items.push(...data.items);
            } catch (error) {
                if (signal.aborted) return;
                failed++;
            }
            active.delete(names.get(shop));
            done++;
            if (!signal.aborted && active.size) updateProgress();
        }
    }

    const workers = Array.from({ length: Math.min(4, shops.length) }, worker);
    reveal(statusText);
    await Promise.all(workers);
    if (signal.aborted) return;
    statusText.textContent = failed ? `Не удалось проверить магазинов: ${failed} из ${shops.length}.` : '';
    if (items.length) {
        showResults(items);
        if (offers.getBoundingClientRect().top >= window.innerHeight - 80) reveal($('.stack'));
    } else if (!failed) {
        statusText.textContent = 'Ничего не найдено. Проверь название или выбери другие магазины.';
    }
});
