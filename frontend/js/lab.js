const LAB_ID = parseInt(document.getElementById("lab-data").dataset.id);

async function startLab() {
    const btn = document.getElementById("btn-start");
    const msg = document.getElementById("status-msg");
    btn.disabled = true;
    msg.textContent = "Starting lab...";
    const res = await fetch(`/lab/${LAB_ID}/start`, { method: "POST" });
    const data = await res.json();
    if (data.success) {
        document.getElementById("btn-stop").disabled = false;
        document.getElementById("container-status").innerHTML =
            `<span class="status-dot active"></span><span>LAB ACTIVE</span>`;
        document.getElementById("lab-panel").classList.add("visible");
        msg.textContent = "";
    } else {
        btn.disabled = false;
        msg.textContent = "Error: " + data.error;
    }
}

async function stopLab() {
    const msg = document.getElementById("status-msg");
    const card = document.querySelector(".action-card");
    card.classList.add("blocked");
    msg.textContent = "";

    const res = await fetch(`/lab/${LAB_ID}/stop`, { method: "POST" });
    const data = await res.json();

    card.classList.remove("blocked");

    if (data.success) {
        document.getElementById("btn-start").disabled = false;
        document.getElementById("btn-stop").disabled = true;
        document.getElementById("container-status").innerHTML =
            `<span class="status-dot"></span><span>LAB INACTIVE</span>`;
        document.getElementById("lab-panel").classList.remove("visible");
        msg.textContent = "";
    } else {
        msg.textContent = "Error: " + data.error;
    }
}

async function submitFlag() {
    const input = document.getElementById("flag-input").value.trim();
    const msg = document.getElementById("flag-msg");
    if (!input) return;
    const res = await fetch(`/lab/${LAB_ID}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ flag: input })
    });
    const data = await res.json();
    if (data.correct) {
        msg.textContent = data.message;
        msg.className = "flag-msg-correct";
        setTimeout(() => location.reload(), 1500);
    } else {
        msg.textContent = data.message || data.error;
        msg.className = "flag-msg-wrong";
    }
}