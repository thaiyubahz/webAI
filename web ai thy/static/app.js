let currentMode = "general";

const modeButtons = document.querySelectorAll(".mode");

modeButtons.forEach(btn => {

    btn.addEventListener("click", () => {

        modeButtons.forEach(b =>
            b.classList.remove("active")
        );

        btn.classList.add("active");

        currentMode = btn.dataset.mode;
    });
});

const askBtn = document.getElementById("askBtn");
const result = document.getElementById("result");
const loading = document.getElementById("loading");

askBtn.addEventListener("click", async () => {

    const question =
        document.getElementById("question").value.trim();

    if (!question) {
        alert("Enter a question");
        return;
    }

    loading.style.display = "block";
    result.innerHTML = "";

    try {

        const response = await fetch("/ask", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question,
                mode: currentMode
            })
        });

        const data = await response.json();

        result.textContent = data.answer;

    } catch (err) {

        result.textContent =
            "Error connecting to server.";

    } finally {

        loading.style.display = "none";
    }
});