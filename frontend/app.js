console.log("Loaded")


document.addEventListener("DOMContentLoaded", () => {
    var theme = window.localStorage.getItem("theme");
    if (theme) document.documentElement.dataset["theme"] = theme;
});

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
            card.querySelector("h1").textContent = item.price + " руб.";
            results.append(card);
        });
    }
    catch (error) {
        console.error(error.message);
    }
}

function toggleMenu(buttonId, panelId) {
    const menuButton = document.getElementById(buttonId);
    const panel = document.getElementById(panelId);

    menuButton.addEventListener('click', function() {
        const expanded = panel.classList.toggle('expanded');
        panel.inert = !expanded;
        menuButton.setAttribute('aria-expanded', String(expanded));
    });
}

toggleMenu('parameters', 'parameters-panel');
toggleMenu('shops', 'shops-panel');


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