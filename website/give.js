(() => {
  const give = document.querySelector(".give");
  const btn = give.querySelector(".give-btn");
  const set = (open) => { give.classList.toggle("open", open); btn.setAttribute("aria-expanded", String(open)); };
  btn.addEventListener("click", () => set(!give.classList.contains("open")));
  document.addEventListener("click", (e) => { if (!give.contains(e.target)) set(false); });
  give.addEventListener("keydown", (e) => { if (e.key === "Escape") { set(false); btn.focus(); } });
})();
