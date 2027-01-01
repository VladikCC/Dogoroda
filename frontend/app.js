const $ = selector => document.querySelector(selector);
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
let translations = {};
const messageValues = new WeakMap();

function translate(key, values = {}, fallback = '') {
    return (translations[key] ?? fallback).replace(/\{(\w+)\}/g, (placeholder, name) => {
        const value = values[name];
        if (Array.isArray(value)) {
            return new Intl.ListFormat(document.documentElement.lang).format(value.map(shopName));
        }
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
const offers = $('#offers');
const progress = $('#loading');
const progressText = $('#progress-text');
const cart = $('.cart');
const statusText = $('#search-message');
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
        image.src = photo;
    } else {
        missingPhoto();
    }
    const link = card.querySelector('a');
    link.textContent = link.title = item.title;
    if (/^(?:https?:)?\/\//i.test(item.url)) link.href = item.url;
    const shop = card.querySelector('.shop');
    shop.textContent = shopName(item.shop);
    setMessage(shop, 'shop_' + item.shop);
    setMessage(card.querySelector('strong'), 'price', { price: Number(item.price) });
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
    for (const key of ['showVariants', 'hideVariants']) {
        const label = document.createElement('span');
        setMessage(label, key);
        hint.append(label);
    }
    const count = document.createElement('span');
    setMessage(count, variants.length === 1 ? 'oneVariant' : 'moreVariants', { count: variants.length });
    trigger.append(count, hint);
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

// Merge each sorted batch into the existing grid without replaying earlier cards.
function addResults(items, batch) {
    if (!batch.length) return;
    let stack = results.firstElementChild;
    if (!stack) {
        stack = document.createElement('div');
        stack.className = 'stack';
        results.append(stack);
    }
    batch.sort((a, b) => a.price - b.price);
    let slot = 0;
    for (const [index, item] of batch.entries()) {
        while (slot < items.length && Number(items[slot].price) <= Number(item.price)) slot++;
        const card = productCard(item);
        card.style.animationDelay = Math.min(index, 12) * 35 + 'ms';
        if (slot === 0) {
            const previous = stack.firstElementChild;
            if (previous) {
                previous.style.animation = 'none';
                stack.after(previous);
            }
            stack.append(card);
        } else {
            results.insertBefore(card, results.children[slot] || null);
        }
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
    for (const element of [cart, progressText, progress]) {
        for (const animation of element.getAnimations()) animation.cancel();
    }
    progressText.style.minHeight = '';
    results.replaceChildren();
    offers.hidden = true;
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
    let next = 0;
    let done = 0;
    const failed = [];

    function updateProgress() {
        setMessage(progressText, 'searchProgress', {
            done, total: shops.length, shops: [...active], count: items.length
        });
    }

    // Each response completes one shop. Keep only a few requests in flight.
    async function worker() {
        while (!signal.aborted && next < shops.length) {
            const shop = shops[next++];
            active.add(shop);
            updateProgress();
            try {
                const data = await fetchJSON('/search/?' + params + '&shops=' + encodeURIComponent(shop) + (shop === 'kufar' && includeUsed ? '&kufar_used=true' : ''), signal);
                if (signal.aborted) return;
                if (data.failed_shops?.includes(shop)) failed.push(shop);
                addResults(items, data.items);
            } catch (error) {
                if (signal.aborted) return;
                failed.push(shop);
            }
            active.delete(shop);
            done++;
            if (!signal.aborted && active.size) updateProgress();
        }
    }

    const workers = Array.from({ length: Math.min(4, shops.length) }, worker);
    progress.hidden = false;
    reveal(progress);
    await Promise.all([...workers, moveCart(true, signal)]);
    if (signal.aborted) return;
    if (items.length > 1) {
        const stack = results.firstElementChild;
        addVariants(stack, stack.firstElementChild, sampleVariants(items.slice(1)));
    }
    // Keep the cart at the same height while the last shop names disappear.
    progressText.style.minHeight = progressText.offsetHeight + 'px';
    setMessage(progressText, 'searchFinished', { done, total: shops.length, count: items.length });
    await moveCart(false, signal);
    if (signal.aborted) return;
    await finishProgress(signal);
    if (signal.aborted) return;
    if (failed.length) setMessage(statusText, 'shopsFailed', { shops: failed });
    if (items.length) {
        if (offers.getBoundingClientRect().top >= window.innerHeight - 80) reveal($('.stack'));
    } else if (!failed.length) {
        setMessage(statusText, 'noResults');
    }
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
