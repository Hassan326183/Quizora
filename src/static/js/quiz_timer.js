// The countdown is DISPLAY ONLY. The server re-checks the deadline on submit (never trust this timer).
(function () {
  const timerEl = document.getElementById("timer");
  const form = document.getElementById("quiz-form");
  if (!timerEl || !form) return;

  let left = parseInt(timerEl.dataset.seconds, 10);

  function render() {
    const m = String(Math.floor(left / 60)).padStart(2, "0");
    const s = String(left % 60).padStart(2, "0");
    timerEl.textContent = m + ":" + s;
    timerEl.classList.toggle("low", left <= 60);
  }

  render();
  const tick = setInterval(function () {
    left -= 1;
    if (left <= 0) {
      clearInterval(tick);
      left = 0;
      render();
      form.submit(); // time is up: send what the student has so far
      return;
    }
    render();
  }, 1000);

  // Autosave (FR-17): send each choice to the server as soon as it is picked.
  form.addEventListener("change", function (e) {
    if (e.target.type !== "radio") return;
    const data = new FormData();
    data.append("question_id", e.target.name.replace("q_", ""));
    data.append("option_id", e.target.value);
    fetch(form.dataset.saveUrl, { method: "POST", body: data });
  });
})();
