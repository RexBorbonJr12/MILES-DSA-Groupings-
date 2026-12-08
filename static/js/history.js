
/* =========================================
   MILES — ALERT HISTORY
   SEARCH / FILTER / SUMMARY
========================================= */

(async function () {
    "use strict";

    const body = document.getElementById("history-body");
    const count = document.getElementById("history-count");
    const searchInput = document.getElementById("history-search");
    const statusElement = document.getElementById("history-status");
    const filterButtons = document.querySelectorAll(".history-filter");

    const totalElement = document.getElementById("history-total");
    const highElement = document.getElementById("history-high");
    const moderateElement = document.getElementById("history-moderate");
    const lowElement = document.getElementById("history-low");

    if (!body || !count) {
        return;
    }

    let allRecords = [];
    let activeFilter = "all";

    /* =====================================
       SUMMARY COUNTS
    ===================================== */

    function updateSummary(records) {
        const total = records.length;

        const high = records.filter(
            alert => alert.classification === "High"
        ).length;

        const moderate = records.filter(
            alert => alert.classification === "Moderate"
        ).length;

        const low = records.filter(
            alert => alert.classification === "Low"
        ).length;

        if (totalElement) {
            totalElement.textContent = total;
        }

        if (highElement) {
            highElement.textContent = high;
        }

        if (moderateElement) {
            moderateElement.textContent = moderate;
        }

        if (lowElement) {
            lowElement.textContent = low;
        }
    }


    /* =====================================
       ARCHIVE STATUS
    ===================================== */

    function updateStatus(message) {
        if (statusElement) {
            statusElement.textContent = message;
        }
    }


    /* =====================================
       FILTER RECORDS
    ===================================== */

    function getFilteredRecords() {
        const searchTerm = searchInput
            ? searchInput.value.trim().toLowerCase()
            : "";

        return allRecords.filter(alert => {
            const classification = (
                alert.classification || ""
            ).toLowerCase();

            const alertId = String(alert.id || "").toLowerCase();
            const zone = String(alert.zone || "").toLowerCase();

            const matchesFilter =
                activeFilter === "all" ||
                classification === activeFilter;

            const matchesSearch =
                alertId.includes(searchTerm) ||
                zone.includes(searchTerm);

            return matchesFilter && matchesSearch;
        });
    }


    /* =====================================
       RENDER TABLE
    ===================================== */

    function renderHistory() {
        const records = getFilteredRecords();

        count.textContent = `${records.length} RECORDS`;

        if (records.length === 0) {
            const message = allRecords.length === 0
                ? "No processed alerts yet. Process the FRONT node in Queue Control."
                : "No records match your search or selected filter.";

            body.innerHTML = `
                <tr>
                    <td colspan="5" class="empty-state">
                        ${MILES.escape(message)}
                    </td>
                </tr>
            `;

            return;
        }

        body.innerHTML = records.map(alert => {
            const alertId = MILES.escape(alert.id || "—");
            const zone = MILES.escape(alert.zone || "—");

            const classification = MILES.escape(
                alert.classification || "Unknown"
            );

            const received = MILES.escape(
                alert.timestamp || "—"
            );

            const processed = MILES.escape(
                alert.processed_at || "—"
            );

            const classificationClass = MILES.className(
                alert.classification
            );

            return `
                <tr>
                    <td>
                        <span class="history-id">
                            #${alertId}
                        </span>
                    </td>

                    <td>${zone}</td>

                    <td>
                        <span class="history-class ${classificationClass}">
                            ${classification}
                        </span>
                    </td>

                    <td>${received}</td>

                    <td>${processed}</td>
                </tr>
            `;
        }).join("");
    }


    /* =====================================
       FILTER BUTTONS
    ===================================== */

    filterButtons.forEach(button => {
        button.addEventListener("click", function () {
            activeFilter = this.dataset.filter || "all";

            filterButtons.forEach(filterButton => {
                filterButton.classList.toggle(
                    "active",
                    filterButton === this
                );
            });

            renderHistory();
        });
    });


    /* =====================================
       SEARCH INPUT
    ===================================== */

    if (searchInput) {
        searchInput.addEventListener("input", function () {
            renderHistory();
        });
    }


    /* =====================================
       LOAD ARCHIVE
    ===================================== */

    async function loadHistory() {
        updateStatus("LOADING RECORDS");

        try {
            const data = await MILES.getAlerts();

            allRecords = data.history || [];

            // Update classification summaries
            updateSummary(allRecords);

            // Update archive status
            updateStatus(
                allRecords.length > 0
                    ? "ARCHIVE LOADED"
                    : "ARCHIVE EMPTY"
            );

            // Render records
            renderHistory();

        } catch (error) {
            console.error(
                "Unable to load alert history:",
                error
            );

            updateStatus("LOAD FAILED");

            body.innerHTML = `
                <tr>
                    <td colspan="5" class="empty-state">
                        Unable to load history.
                        Please refresh the page.
                    </td>
                </tr>
            `;

            count.textContent = "0 RECORDS";

            updateSummary([]);
        }
    }

    loadHistory();
})();
