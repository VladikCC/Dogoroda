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
const mobile = matchMedia('(max-width: 760px)');
const drawer = $('.shop-drawer');
const names = new Map();

// Follow the growing drawer while the page is still too short to scroll to its final position.
let previousHeight = 0;
new ResizeObserver(([entry]) => {
    const height = entry.contentRect.height;
    if (height > previousHeight && mobile.matches && !$('#shops-panel').inert) {
        const overflow = drawer.getBoundingClientRect().bottom - innerHeight;
        if (overflow > 0) window.scrollBy({ top: overflow, behavior: 'instant' });
    }
    previousHeight = height;
}).observe(drawer);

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
        const switching = !panel.inert;
        const oldHeight = mobile.matches && switching ? drawer.offsetHeight : 0;
        categories.querySelector('[aria-expanded=true]')?.setAttribute('aria-expanded', 'false');
        category.setAttribute('aria-expanded', 'true');
        panel.classList.toggle('switching', switching);
        for (const child of panel.children) child.hidden = child !== list;
        panel.inert = false;
        panel.scrollTop = 0;
        panel.classList.add('expanded');
        if (oldHeight && !reducedMotion.matches) {
            drawer.animate([{ height: oldHeight + 'px' }, { height: panel.offsetHeight + 'px' }],
                { duration: 420, easing: 'ease' });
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

$('.clear-query').addEventListener('click', () => {
    query.value = '';
    query.focus();
});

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

// Reserve the first slot for the best offer. All offsets are in full card sizes.
function layoutVariants() {
    const grid = $('#variants');
    if (!grid) return;
    const gap = parseFloat(getComputedStyle(results).columnGap);
    const width = grid.getBoundingClientRect().width;
    const columns = Math.max(1, Math.floor((results.clientWidth + gap + 1) / (width + gap)));
    Array.from(grid.children).forEach((card, index) => {
        const slot = index + 1;
        card.style.setProperty('--column', slot % columns);
        card.style.setProperty('--row', Math.floor(slot / columns));
    });
    return Math.floor(grid.childElementCount / columns);
}

new ResizeObserver(layoutVariants).observe(results);

function addVariants(stack, best, variants) {
    const trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.className = 'more';
    trigger.setAttribute('aria-controls', 'variants');
    trigger.setAttribute('aria-expanded', 'false');
    const hint = document.createElement('span');
    hint.className = 'variant-hint';
    for (const text of ['нажмите, чтобы посмотреть', 'нажмите, чтобы свернуть']) {
        const label = document.createElement('span');
        label.textContent = text;
        hint.append(label);
    }
    trigger.append('ещё ' + variants.length + (variants.length === 1 ? ' вариант' : ' варианта'),
        hint);
    best.append(trigger);

    const grid = document.createElement('div');
    grid.id = 'variants';
    grid.inert = true;
    variants.forEach((item, index) => {
        const card = productCard(item);
        card.style.setProperty('--order', index);
        grid.append(card);
    });
    stack.append(grid);

    stack.addEventListener('click', event => {
        if (event.target.closest('a, #variants')) return;
        const opening = grid.inert;
        const extraRows = opening ? layoutVariants() : 0;
        setExpanded(trigger, opening);
        if (extraRows && best.getBoundingClientRect().bottom + extraRows * best.offsetHeight > innerHeight) {
            stack.scrollIntoView({ block: 'start', behavior: reducedMotion.matches ? 'instant' : 'smooth' });
        }
    });
    stack.addEventListener('focusout', event => {
        if (event.relatedTarget && !stack.contains(event.relatedTarget)) setExpanded(trigger, false);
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
        statusText.textContent = `Идёт поиск: проверено магазинов ${done} из ${shops.length}…\n`
            + `Сейчас ищем на ${[...active].join(', ')}.\nВсего найдено товаров: ${items.length}`;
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
    statusText.textContent = failed ? `Не получилось проверить магазинов: ${failed} из ${shops.length}.` : '';
    if (items.length) {
        showResults(items);
        if (offers.getBoundingClientRect().top >= window.innerHeight - 80) reveal($('.stack'));
    } else if (!failed) {
        statusText.textContent = 'Ничего не найдено. Проверь название или выбери другие магазины.';
    }
});
