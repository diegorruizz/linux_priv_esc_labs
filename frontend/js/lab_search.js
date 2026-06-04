document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("search");
    const searchBtn = document.getElementById("search-btn");

    function filtrarLabs(query) {
        const labs = document.querySelectorAll(".lab-card");

        labs.forEach(lab => {
            const title = lab.querySelector("h2").textContent.toLowerCase();
            const subtitle = lab.querySelector("h3").textContent.toLowerCase();

            lab.style.display = (title.includes(query) || subtitle.includes(query))
                ? ""
                : "none";
        });
    }

    searchBtn.addEventListener("click", () => {
        filtrarLabs(searchInput.value.toLowerCase());
    });

    searchInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            filtrarLabs(searchInput.value.toLowerCase());
        }
    });
});