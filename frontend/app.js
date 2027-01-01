const $ = selector => document.querySelector(selector);
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
let translations = {};
const messageValues = new WeakMap();

function translate(key, values = {}, fallback = '') {
    if (key === 'moreVariants') {
        const form = new Intl.PluralRules(document.documentElement.lang).select(values.count);
        if (form === 'one') key = 'oneVariant';
        if (form === 'many') key = 'manyVariants';
    }
    return (translations[key] ?? fallback).replace(/\{(\w+)\}/g, (placeholder, name) => {
        const value = values[name];
        if (Array.isArray(value)) {
            return new Intl.ListFormat(document.documentElement.lang).format(value.map(shopName));
        }
        if (name === 'condition') return value && translations['condition_' + value]
            ? ' · ' + translations['condition_' + value] : '';
        if (name === 'unit') return value ? ' / ' + (translations['unit_' + value] || value) : '';
        if (name === 'price') {
            return new Intl.NumberFormat(document.documentElement.lang, {
                minimumFractionDigits: 2, maximumFractionDigits: 2
            }).format(value);
        }
        return value ?? placeholder;
    });
}

function applyTranslations(root) {
    for (const element of root.querySelectorAll('[data-lang]')) {
        element.textContent = translate(element.dataset.lang, messageValues.get(element), element.textContent);
    }
    for (const attribute of ['aria-label', 'title']) {
        for (const element of root.querySelectorAll('[data-lang-' + attribute + ']')) {
            const key = element.getAttribute('data-lang-' + attribute);
            element.setAttribute(attribute, translate(key, {}, element.getAttribute(attribute) ?? ''));
        }
    }
}

function setMessage(element, key, values) {
    if (key) element.dataset.lang = key;
    else delete element.dataset.lang;
    messageValues.set(element, values);
    element.textContent = key ? translate(key, values, element.textContent) : '';
}

function cloneLocalized(selector) {
    const fragment = $(selector).content.cloneNode(true);
    applyTranslations(fragment);
    return fragment;
}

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
let switchingTheme = false;
theme.addEventListener('click', async () => {
    const current = localStorage.getItem('theme') || document.documentElement.dataset.theme;
    localStorage.setItem('theme', current === 'dark' ? 'light' : 'dark');
    // Keep rapid clicks, but never start overlapping viewport snapshots.
    if (switchingTheme) return;
    if (reducedMotion.matches || !document.startViewTransition || !CSS.supports('clip-path', 'path("M0 0Z")')) {
        applyTheme();
        pulseIntroArc(true, false);
        return;
    }
    switchingTheme = true;
    try {
        const transition = document.startViewTransition(applyTheme);
        transition.ready.then(() => pulseIntroArc(true), () => {}); // The browser may skip the animation.
        await transition.finished;
    } finally {
        switchingTheme = false;
        applyTheme();
    }
});

function setExpanded(trigger, expanded) {
    trigger.setAttribute('aria-expanded', String(expanded));
    const panel = document.getElementById(trigger.getAttribute('aria-controls'));
    panel.inert = !expanded;
    panel.classList.toggle('expanded', expanded);
}

for (const trigger of [$('#shops'), $('#parameters'), $('#search-help'), $('.lang')]) {
    trigger.addEventListener('click', () => {
        setExpanded(trigger, trigger.getAttribute('aria-expanded') !== 'true');
    });
}

const feedback = $('#feedback');
const feedbackPanel = $('#feedback-panel');
const feedbackContainer = feedback.closest('.footer-feedback');
feedback.addEventListener('click', () => {
    const opening = feedbackPanel.inert;
    setExpanded(feedback, opening);
    if (opening) feedbackPanel.querySelector('a').focus({ preventScroll: true });
});
for (const event of ['click', 'focusin']) {
    document.addEventListener(event, e => {
        if (!feedbackPanel.inert && !feedbackContainer.contains(e.target)) setExpanded(feedback, false);
    });
}
feedbackContainer.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !feedbackPanel.inert) {
        setExpanded(feedback, false);
        feedback.focus({ preventScroll: true });
    }
});

const fuzzy = $('[name="fuzzy-search"]');
const similarity = $('#similarity');
fuzzy.addEventListener('change', () => {
    similarity.disabled = !fuzzy.checked;
});

const categories = $('#shop-categories');
const marketplaces = $('#marketplaces');
const pinnedShops = new Set(['ozon', 'wildberries', 'kufar']);
const panel = $('#shop-category-panel');
const mobile = matchMedia('(max-width: 760px)');
const drawer = $('.shop-drawer');
const names = new Map();

function shopName(id) {
    return translate('shop_' + id, {}, names.get(id) || id);
}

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
    const name = document.createElement('span');
    name.textContent = shop.label;
    setMessage(name, 'shop_' + shop.id);
    label.append(checkbox, name);
    if (shop.id === 'kufar') {
        const row = document.createElement('div');
        row.className = 'kufar-row';
        const usedLabel = document.createElement('label');
        const used = document.createElement('input');
        used.type = 'checkbox';
        used.id = 'kufar-used';
        const caption = document.createElement('span');
        setMessage(caption, 'kufarShowUsed');
        usedLabel.append(used, caption);
        row.append(label, usedLabel);
        container.append(row);
    } else {
        container.append(label);
    }
}

function addCategory({ id, label, shops }) {
    const key = 'category_' + id;
    const list = document.createElement('div');
    list.id = 'shops-' + id;
    list.hidden = true;
    list.role = 'group';
    list.setAttribute('aria-label', translate(key, {}, label));
    list.dataset.langAriaLabel = key;
    for (const shop of shops) addShop(shop, pinnedShops.has(shop.id) ? marketplaces : list);
    if (!list.childElementCount) return;

    const category = document.createElement('button');
    category.type = 'button';
    const caption = document.createElement('span');
    caption.textContent = label;
    setMessage(caption, key);
    category.append(caption, $('#category-arrow').content.cloneNode(true));
    category.setAttribute('aria-controls', list.id);
    category.setAttribute('aria-expanded', 'false');
    category.addEventListener('click', () => {
        if (!list.hidden) {
            const inputs = Array.from(list.querySelectorAll('[name=shops]:enabled'));
            const select = inputs.some(input => !input.checked);
            for (const input of inputs) input.checked = select;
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
    setMessage(catalogStatus, 'catalogLoading');
    try {
        const catalog = await fetchJSON('/search/shops');
        if (!catalog.length) throw new Error('Empty catalog');
        for (const category of catalog) addCategory(category);
        setMessage(catalogStatus);
        submit.disabled = false;
    } catch (error) {
        setMessage(catalogStatus, 'catalogFailed');
        retry.hidden = false;
        console.error(error);
    }
}

retry.addEventListener('click', loadCatalog);

const results = $('#results');
const featuredResults = $('.featured-results');
const offers = $('#offers');
const bestOfferHeading = offers.querySelector('h2');
const sortControl = $('.result-sort');
const sortButton = $('#sort-results');
const sortMenu = $('#sort-options');
const sortOptions = Array.from(sortMenu.children);
let sortOption = sortOptions[0];
let defaultResults = [];
let flatResults = [];
let hasBestOffer = false;
const progress = $('#loading');
const progressText = $('#progress-text');
const cart = $('.cart');
const statusText = $('#search-message');
const limitsText = $('#search-limits');
const loadPages = $('#load-pages');
const query = $('#query');

function updateSearchValidity() {
    query.setCustomValidity(query.value.trim() ? '' : translate('queryRequired'));
    similarity.setCustomValidity('');
    if (!similarity.validity.valid) {
        similarity.setCustomValidity(translate('similarityInvalid'));
    }
}

for (const input of [query, similarity, fuzzy]) input.addEventListener('input', updateSearchValidity);

$('.clear-query').addEventListener('click', () => {
    query.value = '';
    updateSearchValidity();
    query.focus();
});

function productCard(item) {
    const card = $('#product').content.firstElementChild.cloneNode(true);
    const image = card.querySelector('img');
    const missingPhoto = () => image.replaceWith(cloneLocalized('#missing-photo'));
    const photo = item.img?.trim();
    // Some shops return a valid image file for a missing product photo.
    const placeholder = /\/(?:placeholder|no[-_]?(?:image|photo|img))(?:[-_](?:\d+x\d+|product|thumb|available))?\.\w+(?:[?&#]|$)/i;
    const storePlaceholder = /\/(?:default_150x150\.gif|images\/empty\.svg)(?:[?#]|$)/i;
    if (photo && !placeholder.test(photo) && !storePlaceholder.test(photo)) {
        image.onerror = () => {
            // Retry a transient network failure once, unless a new search removed the card.
            image.onerror = missingPhoto;
            if (item.img_fallback) {
                image.src = item.img_fallback;
            } else {
                setTimeout(() => {
                    if (image.isConnected) image.src = photo;
                }, 400);
            }
        };
        image.onload = () => {
            if (image.naturalWidth <= 1 && image.naturalHeight <= 1) missingPhoto();
        };
        // Foxstore search returns 80 px previews. Keep the preview as a fallback.
        image.src = item.shop === 'foxstore'
            ? photo.replace(/^(https:\/\/foxstore\.by\/upload\/)resize_cache\/iblock\/([a-z0-9]+)\/80_80_1\//i, '$1iblock/$2/')
            : photo;
    } else {
        missingPhoto();
    }
    const link = card.querySelector('a');
    link.textContent = link.title = item.title;
    if (/^(?:https?:)?\/\//i.test(item.url)) link.href = item.url;
    const shop = card.querySelector('.shop');
    shop.textContent = shopName(item.shop);
    setMessage(shop, 'shop_' + item.shop);
    const minimum = ['from', 'catalog_min'].includes(item.price_kind);
    const priceKey = item.price_kind === 'check_stock' ? 'priceCheckStock'
        : item.price_kind === 'on_order' ? 'priceOnOrder' : minimum ? 'priceFrom' : 'price';
    setMessage(card.querySelector('strong'), priceKey, {
        price: Number(item.price), unit: item.sell_unit, condition: item.condition
    });
    return card;
}

function layoutFeaturedShop(card) {
    if (!card.isConnected || !card.closest('.stack')) return;
    const shop = card.querySelector('.shop');
    const media = card.querySelector('.card-media');
    const photoWidth = media.getBoundingClientRect().width;
    if (!photoWidth) return;

    const name = document.createRange();
    name.selectNodeContents(shop);
    shop.style.whiteSpace = 'nowrap';
    const nameWidth = name.getBoundingClientRect().width;
    shop.style.removeProperty('white-space');
    if (nameWidth <= photoWidth) {
        if (shop.parentElement !== media) media.append(shop);
    } else {
        const meta = card.querySelector('.card-meta');
        if (shop.parentElement !== meta) meta.prepend(shop);
    }
}

function layoutFeaturedShops() {
    results.querySelectorAll('.stack .card').forEach(layoutFeaturedShop);
}

document.fonts.addEventListener('loadingdone', layoutFeaturedShops);

const featuredShops = new ResizeObserver(entries => {
    requestAnimationFrame(() => {
        for (const { target } of entries) layoutFeaturedShop(target);
    });
});

async function loadVariants(items, query, signal) {
    const byId = new Map(items.map(item => [item.id, item]));
    if (items.length < 3 || byId.size !== items.length) return;
    const response = await fetch('/search/group', {
        method: 'POST',
        signal: AbortSignal.any([signal, AbortSignal.timeout(12000)]),
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, strict_variants: true, offers: items.map(({ id, revision }) => ({ id, revision })) })
    });
    if (!response.ok) return;
    const { featured } = await response.json();
    if (signal.aborted || !featured?.length) return;

    // Validate all moves before touching the streamed grid.
    const seen = new Set();
    const groups = [];
    for (const group of featured) {
        const ids = [group.best_offer_id, ...group.other_offer_ids];
        if (ids.length !== group.offers_count || ids.length === 2) return;
        const members = ids.map(id => byId.get(id));
        for (const [i, item] of members.entries()) {
            if (!item || seen.has(item.id) || (i && +item.price < +members[i - 1].price)) return;
            seen.add(item.id);
        }
        groups.push(members);
    }
    const primary = featuredResults.firstElementChild;
    if (primary && groups[0][0] !== items[0]) return;
    for (const [best, ...variants] of groups) {
        let stack = best.card.closest('.stack');
        if (!stack) {
            stack = document.createElement('div');
            stack.className = 'stack';
            featuredResults.append(stack);
            stack.append(best.card);
            featuredShops.observe(best.card);
        }
        if (variants.length) addVariants(stack, best.card, variants);
    }
    bestOfferHeading.hidden = !primary;
}

// Position cards relative to their own stack, wrapping at the grid edges.
function layoutVariants(grid) {
    const style = getComputedStyle(results);
    const gap = parseFloat(style.columnGap);
    const rect = grid.getBoundingClientRect();
    const step = rect.width + gap;
    const bounds = results.getBoundingClientRect();
    const origin = Math.max(0, Math.floor((rect.left - bounds.left + 1) / step));
    const columns = origin + 1 + Math.max(0, Math.floor((bounds.right - rect.right + 1) / step));
    const rowHeights = [rect.height];
    const slots = Array.from(grid.children, (card, index) => {
        const slot = index < origin ? index : index + 1;
        const row = Math.floor(slot / columns);
        rowHeights[row] = Math.max(rowHeights[row] ?? 0, card.getBoundingClientRect().height);
        return { card, row, column: slot % columns - origin };
    });
    const rowGap = parseFloat(style.rowGap);
    const rowTops = [0];
    for (const height of rowHeights) {
        rowTops.push(rowTops.at(-1) + height + rowGap);
    }
    for (const { card, row, column } of slots) {
        card.style.setProperty('--column', column);
        card.style.setProperty('--row-offset', rowTops[row] + 'px');
    }
    const extraRows = rowHeights.length - 1;
    // Reserve room only where the floating cards extend beyond the results.
    const bottom = grid.parentElement.offsetTop + rowTops.at(-1) - rowGap;
    results.style.setProperty('--expanded-height', Math.ceil(bottom) + 'px');
    return { extraRows, bottom };
}

const variantLayout = new ResizeObserver(() => {
    const grid = results.querySelector('.variants.expanded');
    if (grid) layoutVariants(grid);
});
variantLayout.observe(results);

function closeVariants(trigger) {
    const grid = document.getElementById(trigger.getAttribute('aria-controls'));
    variantLayout.unobserve(grid);
    for (const card of grid.children) variantLayout.unobserve(card);
    setExpanded(trigger, false);
}

function addVariants(stack, best, variants) {
    const trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.className = 'more';
    trigger.setAttribute('aria-controls', 'variants-' + variants[0].id);
    trigger.setAttribute('aria-expanded', 'false');
    const hint = document.createElement('span');
    hint.className = 'variant-hint';
    for (const key of ['showVariants', 'hideVariants']) {
        const label = document.createElement('span');
        setMessage(label, key);
        hint.append(label);
    }
    const count = document.createElement('span');
    setMessage(count, 'moreVariants', { count: variants.length });
    trigger.append(count, hint);
    const media = best.querySelector('.card-media');
    media.insertBefore(trigger, media.querySelector('.shop'));

    const grid = document.createElement('div');
    grid.id = trigger.getAttribute('aria-controls');
    grid.className = 'variants';
    grid.inert = true;
    variants.forEach((item, index) => {
        const card = item.card;
        card.style.setProperty('--order', Math.min(7, index));
        grid.append(card);
        featuredShops.observe(card);
    });
    stack.append(grid);

    stack.addEventListener('click', event => {
        if (event.target.closest('a, .variants')) return;
        if (!grid.inert) {
            closeVariants(trigger);
            return;
        }
        const previous = results.querySelector('.more[aria-expanded="true"]');
        if (previous) closeVariants(previous);
        setExpanded(trigger, true);
        const { extraRows, bottom } = layoutVariants(grid);
        variantLayout.observe(grid);
        for (const card of grid.children) variantLayout.observe(card);
        if (extraRows && results.getBoundingClientRect().top + bottom > innerHeight) {
            stack.scrollIntoView({ block: 'start', behavior: reducedMotion.matches ? 'instant' : 'smooth' });
        }
    });
    stack.addEventListener('focusout', event => {
        if (!grid.inert && event.relatedTarget && !stack.contains(event.relatedTarget)) closeVariants(trigger);
    });
}

document.addEventListener('click', event => {
    const active = results.querySelector('.more[aria-expanded="true"]');
    if (active && !active.closest('.stack').contains(event.target)) closeVariants(active);
});
document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const active = results.querySelector('.more[aria-expanded="true"]');
    if (active) {
        active.focus({ preventScroll: true });
        closeVariants(active);
    }
});

// Match the server's price tie-breaker, regardless of which shop replied first.
function compareOffers(a, b) {
    return a.price - b.price || (a.shop < b.shop ? -1 : a.shop > b.shop ? 1 : 0)
        || (a.url < b.url ? -1 : a.url > b.url ? 1 : 0) || a.id - b.id;
}

function selectSortOption(option) {
    sortOption.setAttribute('aria-pressed', 'false');
    sortOption = option;
    sortOption.setAttribute('aria-pressed', 'true');
    setMessage($('#sort-value'), option.dataset.lang);
}

function sortResults() {
    const mode = sortOption.value;
    const collator = new Intl.Collator(document.documentElement.lang, { numeric: true, sensitivity: 'base' });
    const compare = {
        'price-asc': (a, b) => a.price - b.price,
        'price-desc': (a, b) => b.price - a.price,
        title: (a, b) => collator.compare(a.title, b.title),
        shop: (a, b) => collator.compare(shopName(a.shop), shopName(b.shop))
    }[mode];
    const ordered = compare
        ? [...flatResults].sort((a, b) => compare(a.item, b.item)).map(entry => {
            entry.card ??= productCard(entry.item);
            return entry.card;
        })
        : defaultResults;

    const expanded = results.querySelector('.more[aria-expanded="true"]');
    if (expanded) closeVariants(expanded);
    bestOfferHeading.hidden = mode !== 'default' || !hasBestOffer;
    results.classList.add('reordering');
    const cards = ordered.flatMap(node => node === featuredResults
        ? Array.from(node.children, stack => stack.firstElementChild) : [node]);
    cards.forEach((card, index) => {
        card.style.animation = '';
        card.style.animationDelay = Math.min(index, 12) * 35 + 'ms';
    });
    results.replaceChildren(...ordered);
    applyTranslations(results);
    // Apply animation: none before restarting the existing arrival animations.
    void results.offsetWidth;
    results.classList.remove('reordering');
}

function showSortControl(items) {
    defaultResults = Array.from(results.children);
    flatResults = items.map(item => ({
        item,
        card: item.card.closest('.stack') ? null : item.card
    }));
    hasBestOffer = !bestOfferHeading.hidden;
    sortControl.inert = false;
}

sortButton.addEventListener('click', () => {
    const opening = sortMenu.inert;
    setExpanded(sortButton, opening);
    if (opening) sortOption.focus({ preventScroll: true });
});
sortMenu.addEventListener('click', event => {
    const option = event.target.closest('button');
    if (!option) return;
    setExpanded(sortButton, false);
    sortButton.focus({ preventScroll: true });
    if (option === sortOption) return;
    selectSortOption(option);
    sortResults();
});
sortControl.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !sortMenu.inert) {
        setExpanded(sortButton, false);
        sortButton.focus({ preventScroll: true });
    }
    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault();
        const index = sortOptions.indexOf(document.activeElement);
        const direction = event.key === 'ArrowDown' ? 1 : -1;
        const next = index < 0 ? sortOption : sortOptions[(index + direction + sortOptions.length) % sortOptions.length];
        setExpanded(sortButton, true);
        next.focus({ preventScroll: true });
    }
});
for (const event of ['click', 'focusin']) {
    document.addEventListener(event, e => {
        if (!sortMenu.inert && !sortControl.contains(e.target)) setExpanded(sortButton, false);
    });
}

// Merge each sorted batch into the existing grid without replaying earlier cards.
function addResults(items, batch) {
    if (!batch.length) return;
    let stack = featuredResults.firstElementChild;
    batch.sort(compareOffers);
    batch.forEach((item, index) => {
        item.card = productCard(item);
        item.card.style.animationDelay = Math.min(index, 12) * 35 + 'ms';
    });
    const candidate = batch.find(item => item.matches_query);
    if (candidate && (!stack || compareOffers(candidate, items[0]) < 0)) {
        batch.splice(batch.indexOf(candidate), 1);
        if (!stack) {
            stack = document.createElement('div');
            stack.className = 'stack';
            featuredResults.append(stack);
        } else {
            const previous = items.shift();
            featuredShops.unobserve(previous.card);
            previous.card.querySelector('.card-meta').prepend(previous.card.querySelector('.shop'));
            previous.card.style.animation = 'none';
            batch.push(previous);
            batch.sort(compareOffers);
        }
        stack.replaceChildren(candidate.card);
        featuredShops.observe(candidate.card);
        items.unshift(candidate);
    }
    bestOfferHeading.hidden = !stack;
    let slot = stack ? 1 : 0;
    for (const item of batch) {
        while (slot < items.length && compareOffers(items[slot], item) <= 0) slot++;
        results.insertBefore(item.card, items[slot]?.card ?? null);
        items.splice(slot++, 0, item);
    }
    offers.hidden = false;
}

const introArc = $('.intro-arc-layer');

function stopPulse() {
    for (const animation of introArc.getAnimations({ subtree: true })) {
        if (animation.id === 'pulse') animation.cancel();
    }
}

function pulseIntroArc(themePulse = false, revealTheme = themePulse) {
    if (reducedMotion.matches) return;
    stopPulse();
    const { top, width, height } = introArc.getBoundingClientRect();
    const distance = Math.max(top + height, innerHeight - top) + 32;
    const timing = themePulse
        ? { duration: 400, easing: 'cubic-bezier(.4,.12,.55,1)' }
        : { duration: 2000, delay: 90, easing: 'cubic-bezier(.1,.2,.07,.45)' };
    const arc = introArc.querySelector('.intro-arc');
    const stroke = parseFloat(getComputedStyle(arc).strokeWidth);
    arc.animate([
        { strokeWidth: stroke, easing: themePulse ? 'ease-in-out' : 'linear' },
        { strokeWidth: stroke * (themePulse ? 2.6 : 2), offset: .35, easing: 'ease-in-out' },
        { strokeWidth: stroke }
    ], { id: 'pulse', duration: themePulse ? 620 : 610 });

    // SVG translations use the 180-unit viewBox, the theme mask uses screen pixels.
    for (const direction of ['up', 'down']) {
        const wave = introArc.querySelector('.intro-arc-wave-' + direction);
        const travel = distance * 180 / height * (direction === 'up' ? -1 : 1);
        // Fade before the nearest edge, while the mask continues to the corners.
        const room = direction === 'up' ? top : innerHeight - top - height;
        const fade = Math.max(.01, (themePulse ? .9 : .7) * room / distance);
        wave.animate([
            { transform: 'translateY(0)', opacity: 1, strokeWidth: stroke * (themePulse ? 1.45 : 1.4),
                filter: 'blur(5px)' },
            // Ease the last part of the fade without slowing the moving edge.
            { opacity: .4, offset: fade * .72, easing: 'ease-out' },
            { opacity: 0, offset: fade },
            { transform: `translateY(${travel}px)`, opacity: 0, strokeWidth: stroke * (themePulse ? .6 : 2.5),
                filter: themePulse ? 'blur(32px)' : 'blur(100px)' }
        ], { ...timing, id: 'pulse' });
    }
    if (!revealTheme) return;

    // Match the quadratic curve in the SVG and track the centre of each wave.
    const edge = top + height * 167 / 180;
    const control = top - height * 108 / 180;
    const left = -width * 50 / 1920;
    const right = width - left;
    function band(offset) {
        const upper = `M${left} ${edge - offset} Q${width / 2} ${control - offset} ${right} ${edge - offset}`;
        const lower = `V${edge + offset} Q${width / 2} ${control + offset} ${left} ${edge + offset} Z`;
        return `path("${upper} ${lower}")`;
    }
    document.documentElement.animate([
        { clipPath: band(0) },
        { clipPath: band(distance) }
    ], { ...timing, fill: 'backwards', pseudoElement: '::view-transition-new(root)' });
}

reducedMotion.addEventListener('change', () => {
    if (reducedMotion.matches) stopPulse();
});

async function finishProgress(signal) {
    if (!reducedMotion.matches) {
        const fade = progressText.animate([
            { opacity: 1 }, { opacity: 0, translate: '0 -.75rem' }
        ], { delay: 300, duration: 320, easing: 'ease', fill: 'forwards' });
        await fade.finished.catch(() => {});
        if (signal.aborted) return;
        const collapse = progress.animate([
            { height: progress.offsetHeight + 'px', marginTop: getComputedStyle(progress).marginTop },
            { height: '0px', marginTop: '0px' }
        ], { delay: 500, duration: 320, easing: 'ease', fill: 'forwards' });
        await collapse.finished.catch(() => {});
        if (signal.aborted) return;
    }
    progress.hidden = true;
}

async function moveCart(entering, signal) {
    if (reducedMotion.matches) return;
    const animation = cart.animate(entering ? [
        { transform: 'translateX(calc(-100% - var(--gutter) - 1rem))' },
        { transform: 'translateX(10%) rotate(5deg)', offset: .78 },
        { transform: 'none' }
    ] : [
        { transform: 'none' },
        { transform: 'translateX(-12%) rotate(-5deg)', offset: .28 },
        { transform: 'translateX(210%) rotate(-8deg)' }
    ], {
        duration: entering ? 520 : 390,
        easing: entering ? 'cubic-bezier(.16,.76,.32,1)' : 'ease-in',
        fill: 'forwards'
    });
    const cancel = () => animation.cancel();
    signal.addEventListener('abort', cancel, { once: true });
    await animation.finished.catch(() => {});
    signal.removeEventListener('abort', cancel);
    if (entering) animation.cancel();
}

let currentSearch;
$('form').addEventListener('submit', async event => {
    event.preventDefault();
    query.value = query.value.trim();
    updateSearchValidity();
    if (!query.reportValidity() || submit.disabled) return;
    if (!similarity.validity.valid) {
        setExpanded($('#parameters'), true);
        similarity.reportValidity();
        return;
    }
    const shops = Array.from(document.querySelectorAll('[name=shops]:checked'), input => input.value);
    currentSearch?.abort();
    loadPages.hidden = true;
    loadPages.onclick = null;
    setMessage(limitsText);
    for (const element of [cart, progressText, progress]) {
        for (const animation of element.getAnimations()) animation.cancel();
    }
    progressText.style.minHeight = '';
    const expanded = results.querySelector('.more[aria-expanded="true"]');
    if (expanded) closeVariants(expanded);
    featuredShops.disconnect();
    featuredResults.replaceChildren();
    results.replaceChildren(featuredResults);
    offers.hidden = true;
    sortControl.inert = true;
    setExpanded(sortButton, false);
    selectSortOption(sortOptions[0]);
    defaultResults = [];
    flatResults = [];
    hasBestOffer = false;
    setMessage(statusText);
    if (!shops.length) {
        progress.hidden = true;
        setExpanded($('#shops'), true);
        setMessage(statusText, 'selectShop');
        reveal($('#shops'));
        return;
    }

    pulseIntroArc();
    currentSearch = new AbortController();
    const { signal } = currentSearch;
    const params = new URLSearchParams({
        query: query.value,
        fuzzy_search: fuzzy.checked,
        inaccuracy: fuzzy.checked ? 100 - similarity.valueAsNumber : 10
    });
    const includeUsed = $('#kufar-used')?.checked;
    const items = [];
    const active = new Set();
    const seen = new Set();
    let next = 0;
    let done = 0;
    const failed = new Set();
    const limited = [];
    const pages = new Map();

    async function fetchBatch(shop, page) {
        const request = new URLSearchParams(params);
        request.set('shops', shop);
        if (page) request.set('page', page);
        else if (shop === '4mobile' || shop === 'mamashop') request.set('preview', 'true');
        if (shop === 'kufar' && includeUsed) request.set('kufar_used', 'true');
        const data = await fetchJSON('/search/?' + request, signal);
        if (signal.aborted) return [];
        const following = data.next_pages?.[shop];
        if (following) pages.set(shop, following);
        if (data.failed_shops?.includes(shop)) failed.add(shop);
        else {
            failed.delete(shop);
            if (!following) pages.delete(shop);
        }
        if (data.limited_shops?.includes(shop)) limited.push(shop);
        return data.items.filter(item => {
            if (!item.id && !item.url) return true;
            const key = item.id ?? item.url;
            if (seen.has(key)) return false;
            seen.add(key);
            return true;
        });
    }

    function updateProgress() {
        setMessage(progressText, 'searchProgress', {
            done, total: shops.length, shops: [...active], count: items.length
        });
    }

    // Show slow stores immediately. Only prefetch another batch after a fast first page.
    async function worker() {
        while (!signal.aborted && next < shops.length) {
            const shop = shops[next++];
            active.add(shop);
            updateProgress();
            try {
                const started = performance.now();
                const batch = await fetchBatch(shop);
                if (signal.aborted) return;
                addResults(items, batch);
                if (pages.has(shop) && !failed.has(shop) && performance.now() - started < 5000) {
                    updateProgress();
                    const following = await fetchBatch(shop, pages.get(shop));
                    if (signal.aborted) return;
                    addResults(items, following);
                }
            } catch (error) {
                if (signal.aborted) return;
                failed.add(shop);
            }
            active.delete(shop);
            done++;
            if (!signal.aborted && active.size) updateProgress();
        }
    }

    const workers = Array.from({ length: Math.min(4, shops.length) }, worker);
    progress.hidden = false;
    reveal(progress);
    const entering = moveCart(true, signal);
    await Promise.all(workers);
    if (signal.aborted) return;
    try {
        await loadVariants(items, params.get('query'), signal);
    } catch (error) {
        if (!signal.aborted) console.warn('Could not load additional offers', error);
    }
    await entering;
    if (signal.aborted) return;
    // Keep the cart at the same height while the last shop names disappear.
    progressText.style.minHeight = progressText.offsetHeight + 'px';
    setMessage(progressText, 'searchFinished', { done, total: shops.length, count: items.length });
    await moveCart(false, signal);
    if (signal.aborted) return;
    await finishProgress(signal);
    if (signal.aborted) return;
    function updateStatus() {
        setMessage(statusText, failed.size ? 'shopsFailed' : items.length || pages.size ? null : 'noResults',
            { shops: [...failed] });
        if (limited.length) setMessage(limitsText, 'shopLimits', { shops: limited });
        loadPages.hidden = !pages.size;
        loadPages.disabled = false;
        if (pages.size) setMessage(loadPages, 'loadPages', { shops: [...pages.keys()] });
    }

    updateStatus();
    if (items.length) {
        showSortControl(items);
        if (offers.getBoundingClientRect().top >= window.innerHeight - 80) reveal(sortControl);
    }
    loadPages.onclick = async () => {
        loadPages.disabled = true;
        setMessage(loadPages, 'loadingPages', { shops: [...pages.keys()] });
        const batches = await Promise.all([...pages].map(async ([shop, page]) => {
            try {
                return await fetchBatch(shop, page);
            } catch {
                failed.add(shop);
                return [];
            }
        }));
        if (signal.aborted) return;
        const batch = batches.flat();
        if (batch.length) {
            // Regroup the full set so a cheaper later offer can become the best one.
            sortControl.inert = true;
            featuredShops.disconnect();
            featuredResults.replaceChildren();
            results.replaceChildren(featuredResults);
            const combined = items.splice(0).concat(batch);
            addResults(items, combined);
            try {
                await loadVariants(items, params.get('query'), signal);
            } catch (error) {
                if (!signal.aborted) console.warn('Could not regroup offers', error);
            }
            if (signal.aborted) return;
            showSortControl(items);
            if (sortOption.value !== 'default') sortResults();
        }
        updateStatus();
    };
});

const language = $('.language');
const languageButton = $('.lang');
const languages = $('#languages');
const options = Array.from(languages.children);
let translationRequest;

async function selectLanguage(option) {
    translationRequest?.abort();
    translationRequest = new AbortController();
    const { signal } = translationRequest;
    try {
        const messages = await fetchJSON('/lang/' + option.lang + '.json', signal);
        if (signal.aborted) return false;
        translations = messages;
        document.documentElement.lang = option.lang;
        applyTranslations(document);
        layoutFeaturedShops();
        if (['title', 'shop'].includes(sortOption.value)) sortResults();
        updateSearchValidity();
        for (const button of options) button.setAttribute('aria-pressed', String(button === option));
        localStorage.setItem('language', option.lang);
        return true;
    } catch (error) {
        if (!signal.aborted) console.error(error);
        return false;
    }
}

for (const option of options) {
    option.addEventListener('click', () => {
        selectLanguage(option);
        setExpanded(languageButton, false);
        languageButton.focus();
    });
}
for (const event of ['click', 'focusin']) {
    document.addEventListener(event, e => {
        if (!languages.inert && !language.contains(e.target)) setExpanded(languageButton, false);
    });
}
language.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !languages.inert) {
        setExpanded(languageButton, false);
        languageButton.focus();
    }
});

const preferred = localStorage.getItem('language') || new Intl.Locale(navigator.language).language;
const initialLanguage = options.find(option => option.lang === preferred) || options[0];
selectLanguage(initialLanguage).then(async loaded => {
    if (!loaded && initialLanguage !== options[0] && translationRequest === initialTranslationRequest) {
        await selectLanguage(options[0]);
    }
    loadCatalog();
});
const initialTranslationRequest = translationRequest;
