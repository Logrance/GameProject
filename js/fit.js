// Scales the fixed 800x900 board (and the title card) down to fit smaller
// windows. Purely visual: the game's own coordinates are unaffected.
function fitBoard() {
    const margin = 40;
    const scale = Math.min(1, (window.innerWidth - margin) / 800, (window.innerHeight - margin) / 900);
    document.documentElement.style.setProperty("--fit", scale);
}

fitBoard();
window.addEventListener("resize", fitBoard);
