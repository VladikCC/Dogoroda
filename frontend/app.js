console.log("Loaded")


document.addEventListener("DOMContentLoaded", () => {
    var theme = window.localStorage.getItem("theme");
    if (theme) document.documentElement.dataset["theme"] = theme;
});

const fontOptions = {
    heading: {
        storageKey: "heading-font",
        elementId: "heading-font",
        available: ["Geologica", "Mulish"],
        default: "Geologica",
        property: "--heading-font-family"
    },
    text: {
        storageKey: "text-font",
        elementId: "text-font",
        available: ["Rubik", "Onest", "Libre Franklin"],
        default: "Rubik",
        property: "--body-font-family"
    }
};

for (const setting of Object.values(fontOptions)) {
    const select = document.getElementById(setting.elementId);
    const savedFont = window.localStorage.getItem(setting.storageKey);
    const font = setting.available.includes(savedFont) ? savedFont : setting.default;

    select.value = font;
    document.documentElement.style.setProperty(setting.property, `"${font}", sans-serif`);
    select.addEventListener("change", () => {
        document.documentElement.style.setProperty(setting.property, `"${select.value}", sans-serif`);
        window.localStorage.setItem(setting.storageKey, select.value);
    });
}

const results = document.getElementById("results")
const loading = document.getElementById("loading")

const button = document.querySelector("button");
const input = document.querySelector("input");


button.addEventListener("click", () => {
    const query = input.value;

    const shops = [];
    
    const shops_checkboxes = document.getElementsByName("shops");
    for (const shop of shops_checkboxes) {
        if (shop.checked) {
            shops.push(shop.value);
        }
    }

    var url = "/search";
    // url.pathname = "search/";
    // url.searchParams.append("query", encodeURIComponent(query));
    // url.searchParams.append("shops", shops.join('-'));

    url += `/?query=${encodeURIComponent(query)}`
    url += `&shops=${shops.join('-')}`
    const fuzzySearch = document.querySelector('[name="fuzzy-search"]').checked;
    const fuzzinessInput = document.getElementById('search-fuzziness');
    if (fuzzySearch && !fuzzinessInput.reportValidity()) return;
    const inaccuracy = fuzzinessInput.validity.valid ? fuzzinessInput.value : 10;
    url += `&fuzzy_search=${fuzzySearch}&inaccuracy=${encodeURIComponent(inaccuracy)}`

    results.replaceChildren();

    let dots = window.setInterval(() => {
        if (loading.innerHTML.length > 2)
            loading.innerHTML = '.'
        else
            loading.innerHTML += '.'
    }, 400)

    console.log(url);
    getData(url).then(() => {
        clearInterval(dots)
        loading.innerHTML = ''
    });
})


document.addEventListener('keypress', function(event) {
    if (event.key === 'Enter') {
        button.click()
    }
})

async function getData(url) {
    try {
        const response = await fetch(url)
        if (!response.ok) {
            throw new Error(`Response status: ${response.status}`);
        }

        console.log(response)

        const result = await response.json();

        console.log(result);

        const cardTemplate = document.createElement("template");
        cardTemplate.innerHTML = `
            <div class="result">
                <img class="item-img" alt="">
                <a class="item-link"><h2></h2></a>
                <p></p>
                <h1></h1>
            </div>
        `;

        result.items.forEach(item => {
            const card = cardTemplate.content.cloneNode(true);
            const image = card.querySelector(".item-img");
            const link = card.querySelector(".item-link");

            if (item.img) {
                image.src = item.img;
            }
            if (/^(?:https?:)?\/\//i.test(item.url)) {
                link.href = item.url;
            }

            link.querySelector("h2").textContent = item.title;
            card.querySelector("p").textContent = item.shop;
            const currency = ["ozon", "wildberries"].includes(item.shop) ? " BYN" : " руб.";
            card.querySelector("h1").textContent = item.price + currency;
            results.append(card);
        });
    }
    catch (error) {
        console.error(error.message);
    }
}

function toggleMenu(buttonId, panelId, onToggle) {
    const menuButton = document.getElementById(buttonId);
    const panel = document.getElementById(panelId);

    menuButton.addEventListener('click', function() {
        const expanded = panel.classList.toggle('expanded');
        panel.inert = !expanded;
        menuButton.setAttribute('aria-expanded', String(expanded));
        onToggle?.(expanded);
    });
}

toggleMenu('parameters', 'parameters-panel');
const categoryPanel = document.getElementById('shop-category-panel');
const shopMenuContent = document.querySelector('.shop-menu-content');
const shopCategories = document.getElementById('shop-categories');
const catalogStatus = document.getElementById('shop-catalog-status');
const catalogRetry = document.getElementById('retry-shop-catalog');
let activeCategory = null;

function selectShopCategory(category) {
    if (activeCategory) {
        activeCategory.setAttribute('aria-expanded', 'false');
    }

    if (category) {
        categoryPanel.querySelectorAll('.shop-list').forEach(list => {
            list.hidden = list.id !== category.getAttribute('aria-controls');
        });
        category.setAttribute('aria-expanded', 'true');
        categoryPanel.querySelector('.shop-category-content').scrollTop = 0;
    }

    activeCategory = category;
    categoryPanel.classList.toggle('expanded', Boolean(category));
    categoryPanel.inert = !category;
}

async function loadShopCatalog() {
    catalogRetry.hidden = true;
    catalogStatus.textContent = 'Загрузка магазинов…';
    try {
        const response = await fetch('/search/shops');
        if (!response.ok) throw new Error(`Response status: ${response.status}`);
        const categories = await response.json();
        const labels = document.createDocumentFragment();
        const lists = document.createDocumentFragment();
        const topLevelShops = new Set(
            Array.from(document.querySelectorAll('.marketplace-options input[name="shops"]'), checkbox => checkbox.value)
        );

        for (const { id, label, shops } of categories) {
            const list = document.createElement('div');
            list.id = `shops-${id}`;
            list.className = 'shop-list';
            list.hidden = true;
            list.setAttribute('role', 'group');
            list.setAttribute('aria-label', label);

            for (const [actionLabel, selected] of [['Выбрать все', true], ['Убрать все', false]]) {
                const action = document.createElement('button');
                action.type = 'button';
                action.className = 'row colored shop-list-action';
                action.textContent = actionLabel;
                action.addEventListener('click', () => {
                    for (const checkbox of list.querySelectorAll('input[name="shops"]')) {
                        checkbox.checked = selected;
                    }
                });
                list.append(action);
            }

            const category = document.createElement('button');
            category.type = 'button';
            category.className = 'shop-category';
            category.textContent = label;
            category.setAttribute('aria-controls', list.id);
            category.setAttribute('aria-expanded', 'false');
            category.addEventListener('click', () => {
                selectShopCategory(activeCategory === category ? null : category);
            });

            for (const shop of shops) {
                if (topLevelShops.has(shop.id)) continue;
                const checkbox = document.createElement('input');
                checkbox.type = 'checkbox';
                checkbox.name = 'shops';
                checkbox.value = shop.id;
                checkbox.checked = shop.selected;
                const shopLabel = document.createElement('label');
                shopLabel.append(shop.label, checkbox);
                list.append(shopLabel);
            }

            labels.append(category);
            lists.append(list);
        }

        shopCategories.replaceChildren(labels);
        categoryPanel.querySelector('.shop-category-content').replaceChildren(lists);
        catalogStatus.textContent = '';
        button.disabled = false;
    } catch (error) {
        catalogStatus.textContent = 'Не удалось загрузить список магазинов.';
        catalogRetry.hidden = false;
        console.error(error.message);
    }
}

toggleMenu('shops', 'shops-panel', expanded => {
    if (!expanded) selectShopCategory(null);
});

new ResizeObserver(() => {
    const height = shopMenuContent.getBoundingClientRect().height;
    categoryPanel.style.setProperty('--shop-category-max-height', `${height}px`);
}).observe(shopMenuContent, { box: 'border-box' });
catalogRetry.addEventListener('click', loadShopCatalog);
loadShopCatalog();


// theme switching

if (window.matchMedia?.("prefers-color-scheme: dark").matches) {
    document.documentElement.dataset["theme"] = "dark";
} else {
    document.documentElement.dataset["theme"] = "light";
}

window
    .matchMedia("(prefers-color-scheme: dark)")
    .addEventListener("change", (event) => {
        document.documentElement.dataset["theme"] = event.matches
        ? "dark"
        : "light";
    });

function togglePreferredTheme() {
    if (document.documentElement.dataset["theme"] === "light") {
        document.documentElement.dataset["theme"] = "dark";
        window.localStorage.setItem("theme", "dark");
        return;
    }

    document.documentElement.dataset["theme"] = "light";
    window.localStorage.setItem("theme", "light");
}

var themeSwitch = document.getElementsByClassName("theme")[0];
themeSwitch.addEventListener("click", () => {
    togglePreferredTheme()
})
