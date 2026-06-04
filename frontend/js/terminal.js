const LAB_ID = parseInt(document.getElementById("lab-data").dataset.id);
const term = new Terminal({
    cursorBlink: true,
    fontSize: 15,
    fontFamily: "'Courier New', monospace",
    allowTransparency: true,
    theme: {
        background: "rgba(0,0,0,0)",
        foreground: "#75ff00",
        cursor: "#75ff00",
        selection: "rgba(117,255,0,0.2)",
    },
    convertEol: true,
});

const fitAddon = new FitAddon.FitAddon();
term.loadAddon(fitAddon);
term.open(document.getElementById("terminal-container"));
fitAddon.fit();

const proto = window.location.protocol === "https:" ? "wss" : "ws";
const ws = new WebSocket(`${proto}://${window.location.host}/ws/terminal/${LAB_ID}`);
ws.binaryType = "arraybuffer";

function sendResize() {
    if (ws.readyState === WebSocket.OPEN) {
        ws.send(new TextEncoder().encode(JSON.stringify({
            type: "resize",
            rows: term.rows,
            cols: term.cols
        })));
    }
}

ws.onopen = () => {
    fitAddon.fit();
    sendResize();
    term.focus();
};

ws.onclose = () => {
    term.write("\r\n\r\n[ Connection closed ]\r\n");
};

ws.onmessage = (event) => {
    if (event.data instanceof ArrayBuffer) {
        term.write(new Uint8Array(event.data));
    } else {
        term.write(event.data);
    }
};

term.onData((data) => {
    if (ws.readyState === WebSocket.OPEN) {
        ws.send(new TextEncoder().encode(data));
    }
});

// Autoajuste al redimensionar la ventana
window.addEventListener("resize", () => {
    fitAddon.fit();
    sendResize();
});