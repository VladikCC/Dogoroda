console.log("Loaded")

const results = document.getElementById("results")
const loading = document.getElementById("loading")

const button = document.querySelector("button");
const input = document.querySelector("input");

button.addEventListener("click", () => {
    const query = input.value;
    const url = `/search/${encodeURIComponent(query)}`;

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