const form = document.getElementById("quiz-form");

const timer = document.getElementById("timer");

const statusText = document.getElementById("save-status");

const seconds = Number(timer.dataset.seconds);

const deadline = Date.now() + seconds * 1000;

let queue = Promise.resolve();

let pending = 0;

let failed = new Set();

let closed = false;


form.addEventListener("submit", function(event) {

    event.preventDefault();

});


form.addEventListener("change", function(event) {

    if (closed || event.target.type !== "radio") {

        return;

    }

    const questionId = Number(
        event.target.name.slice(2)
    );

    const optionId = Number(
        event.target.value
    );

    const data = {

        question_id: questionId,

        option_id: optionId

    };

    pending++;

    statusText.textContent = "Saving answer...";

    queue = queue.then(async function() {

        try {

            const response = await fetch(
                form.dataset.saveUrl,
                {
                    method: "POST",

                    headers: {

                        "Content-Type": "application/json",

                        "X-CSRF-Token":
                            form.elements.csrf_token.value

                    },

                    body: JSON.stringify(data)

                }
            );

            if (!response.ok) {

                throw new Error("Save failed");

            }

            failed.delete(questionId);

        }

        catch (error) {

            failed.add(questionId);

        }

        finally {

            pending--;

            if (closed) {

                statusText.textContent =
                    "Time expired. Unsaved answers: "
                    + failed.size;

            }

            else if (pending > 0) {

                statusText.textContent =
                    "Saving answers...";

            }

            else if (failed.size > 0) {

                statusText.textContent =
                    "Save failed. Select the affected answer again.";

            }

            else {

                statusText.textContent =
                    "All selected answers saved successfully.";

            }

        }

    });

});


function tick() {

    const remaining = Math.max(

        0,

        Math.ceil(
            (deadline - Date.now()) / 1000
        )

    );

    const minutes = Math.floor(
        remaining / 60
    );

    const secs = remaining % 60;

    timer.textContent =

        String(minutes).padStart(2, "0")

        + ":"

        + String(secs).padStart(2, "0");

    if (remaining === 0) {

        closed = true;

        clearInterval(interval);

        const inputs = form.querySelectorAll(
            'input[type="radio"]'
        );

        inputs.forEach(function(input) {

            input.disabled = true;

        });

        statusText.textContent =
            "Time expired. Answers can no longer be changed.";

    }

}


window.addEventListener("beforeunload", function(event) {

    if (pending > 0 || failed.size > 0) {

        event.preventDefault();

        event.returnValue = "";

    }

});


const interval = setInterval(tick, 250);

tick();