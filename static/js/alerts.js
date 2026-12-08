
(async function () {
    const list = document.getElementById("alerts-list");
    const count = document.getElementById("alert-count");
    const form = document.getElementById("alert-form");

    // =========================================
    // RENDER PENDING ALERTS
    // =========================================

    function render(records) {
        count.textContent = `${records.length} PENDING`;

        if (!records.length) {
            list.innerHTML = `
                <div class="empty-state">
                    No pending alerts. Add a new alert to enqueue a record.
                </div>
            `;
            return;
        }

        list.innerHTML = records.map((alert, index) => `
            <article class="alert-row">

                <div class="alert-index">
                    ${String(index + 1).padStart(2, "0")}
                </div>

                <div class="alert-info">
                    <b>
                        Alert #${MILES.escape(alert.id)}
                    </b>

                    <small>
                        ${MILES.escape(alert.zone)}
                        ·
                        ${MILES.escape(alert.timestamp)}
                    </small>
                </div>

                <div class="alert-meta">

                    <span class="class-label ${MILES.className(alert.classification)}">
                        ${MILES.escape(alert.classification.toUpperCase())}
                    </span>

                    <small>
                        AQI ${MILES.escape(alert.aqi)}
                    </small>

                </div>

            </article>
        `).join("");
    }


    // =========================================
    // REFRESH QUEUE DATA
    // =========================================

    async function refresh() {
        const data = await MILES.getAlerts();

        render(data.pending);
    }


    // =========================================
    // REGISTER NEW ALERT
    // =========================================

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const payload = Object.fromEntries(
            new FormData(form).entries()
        );

        try {
            const response = await fetch("/api/alerts/enqueue", {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message);
            }

            MILES.toast(data.message);

            // Reset form after successful registration
            form.reset();

            // Restore default AQI value
            form.querySelector('[name="aqi"]').value = 68;

            // Update pending alert list
            await refresh();

        } catch (error) {
            MILES.toast(error.message);
        }
    });


    // =========================================
    // INITIALIZE ALERT CENTER
    // =========================================

    refresh().catch(function () {
        MILES.toast("Could not load alerts.");
    });

})();
