const form = document.getElementById("question-form");
const questionInput = document.getElementById("question");
const result = document.getElementById("result");
const button = form.querySelector("button");

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const question = questionInput.value.trim();

    if (!question) {
        result.textContent = "Please enter a question.";
        return;
    }

    button.disabled = true;
    result.textContent = "Finding an answer…";

    try {
        const response = await fetch("/api/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question: question }),
        });

        const data = await response.json();

        if(!response.ok) {
            result.textContent = "We couldn't process your question. Please try again.";

            if(typeof data.detail === "string") {
                result.textContent = data.detail;
            }

            return;
        }
        result.textContent = "";

        const answer = document.createElement("p");
        answer.textContent = data.answer;
        result.appendChild(answer);

        if (data.sources.length > 0) {
            const heading = document.createElement("h2");
            heading.textContent = "Sources";
            result.appendChild(heading);

            const list = document.createElement("ul");

            for (const source of data.sources) {
                const item = document.createElement("li");
                item.textContent = `${source.title} (${source.chunk_id})`;
                list.appendChild(item);
            }

            result.appendChild(list);
        }
    } catch {
        result.textContent = "We couldn't get an answer. Please try again later.";
    } finally {
        button.disabled = false;
    }
});