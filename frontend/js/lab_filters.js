document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("search");
    const searchBtn = document.getElementById("search-btn");
    let statusValue = "all";
    let difficultyValue = "all";

    function filtrarLabs() {
        const query = searchInput.value.toLowerCase();
        const labs = document.querySelectorAll(".lab-card");
        labs.forEach(lab => {
            const title = lab.querySelector("h2").textContent.toLowerCase();
            const subtitle = lab.querySelector("h3").textContent.toLowerCase();
            const difficulty = ["easy", "medium", "hard"].find(d => lab.classList.contains(d)) || "";
            const status = lab.querySelector(".status").textContent.trim().toLowerCase();

            const matchesText = title.includes(query) || subtitle.includes(query);
            const matchesDifficulty = (difficultyValue === "all") || difficulty === difficultyValue;
            const matchesStatus = (statusValue === "all") || status.includes(statusValue);

            lab.closest('.lab-card-link').style.display = (matchesText && matchesDifficulty && matchesStatus)
                ? ""
                : "none";
        });
    }

    document.querySelectorAll('#dropdown-status .dropdown-content a').forEach(opt => {
        opt.addEventListener('click', (e) => {
            e.preventDefault();
            statusValue = opt.dataset.value;
            document.querySelector('#dropdown-status .dropbtn').firstChild.textContent = opt.textContent + ' ';
            document.querySelectorAll('#dropdown-status a').forEach(a => a.classList.remove('active'));
            opt.classList.add('active');
            filtrarLabs();
        });
    });

    document.querySelectorAll('#dropdown-difficulty .dropdown-content a').forEach(opt => {
        opt.addEventListener('click', (e) => {
            e.preventDefault();
            difficultyValue = opt.dataset.value;
            document.querySelector('#dropdown-difficulty .dropbtn').firstChild.textContent = opt.textContent + ' ';
            document.querySelectorAll('#dropdown-difficulty a').forEach(a => a.classList.remove('active'));
            opt.classList.add('active');
            filtrarLabs();
        });
    });

    searchBtn.addEventListener("click", filtrarLabs);
    searchInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") filtrarLabs();
    });
});