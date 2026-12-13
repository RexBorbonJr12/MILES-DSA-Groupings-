(async function () {
    const visual = document.getElementById("queue-visual");
    const count = document.getElementById("queue-count");
    const front = document.getElementById("front-pointer");
    const rear = document.getElementById("rear-pointer");
    const size = document.getElementById("size-pointer");
    const status = document.getElementById("queue-status");

    const processBtn = document.getElementById("process-btn");
    const resetBtn = document.getElementById("reset-btn");

    let currentRecords = [];
    let isProcessing = false;

    // =========================================
    // RENDER QUEUE
    // =========================================

    function render(records, enteringId = null) {
        currentRecords = records;

        count.textContent = `${records.length} NODES`;

        size.textContent = String(records.length).padStart(2, "0");

        front.textContent = records.length
            ? `Alert #${records[0].id}`
            : "NULL";

        rear.textContent = records.length
            ? `Alert #${records[records.length - 1].id}`
            : "NULL";

        status.textContent = records.length
            ? "READY TO PROCESS"
            : "QUEUE EMPTY";

        // Empty queue
        if (!records.length) {
            visual.classList.add("empty");

            visual.innerHTML = `
                <div class="queue-empty">
                    Queue is empty. Add an alert from Alert Center.
                </div>
            `;

            return;
        }

        visual.classList.remove("empty");

        // Render queue nodes and NEXT connectors
        visual.innerHTML = records.map((alert, index) => {
            const isFront = index === 0;
            const isRear = index === records.length - 1;
            const isEntering = String(alert.id) === String(enteringId);

            return `
                <article class="
                    fifo-node
                    ${isFront ? "front-node" : ""}
                    ${isRear ? "rear-node" : ""}
                    ${isEntering ? "is-entering" : ""}
                ">
                    <span class="node-id">
                        #${MILES.escape(alert.id)}
                    </span>

                    <span class="node-class ${MILES.className(alert.classification)}">
                        ${MILES.escape(alert.classification.toUpperCase())}
                    </span>

                    <span class="node-zone">
                        ${MILES.escape(alert.zone)}
                    </span>

                    <span class="node-time">
                        ${MILES.escape(alert.timestamp)}
                    </span>
                </article>

                ${
                    index < records.length - 1
                        ? '<div class="node-connector"></div>'
                        : ""
                }
            `;
        }).join("");
    }

    // =========================================
    // LOAD QUEUE DATA
    // =========================================

    async function refresh(enteringId = null) {
        const data = await MILES.getAlerts();

        render(data.pending, enteringId);
    }

    // =========================================
    // PROCESS FRONT — DEQUEUE
    // =========================================

    processBtn.addEventListener("click", async function () {
        if (isProcessing) return;

        if (!currentRecords.length) {
            MILES.toast("Queue is empty.");
            return;
        }

        isProcessing = true;
        processBtn.disabled = true;

        const firstNode = visual.querySelector(".front-node");

        try {
            // Highlight the FRONT node before dequeue
            if (firstNode) {
                firstNode.classList.add("is-processing");

                await new Promise(resolve => {
                    setTimeout(resolve, 450);
                });

                firstNode.classList.remove("is-processing");
                firstNode.classList.add("is-removing");

                await new Promise(resolve => {
                    setTimeout(resolve, 450);
                });
            }

            // Remove the oldest alert from the queue
            const response = await fetch("/api/alerts/dequeue", {
                method: "POST"
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || "Could not process alert.");
            }

            MILES.toast(data.message);

            await refresh();
        } catch (error) {
            MILES.toast(error.message || "Could not process alert.");
            await refresh().catch(() => {});
        } finally {
            isProcessing = false;
            processBtn.disabled = false;
        }
    });

    // =========================================
    // RESET DEMO
    // =========================================

    resetBtn.addEventListener("click", async function () {
        if (isProcessing) return;

        isProcessing = true;
        resetBtn.disabled = true;

        try {
            const response = await fetch("/api/alerts/reset-demo", {
                method: "POST"
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || "Could not reset demo.");
            }

            MILES.toast(data.message);

            await refresh();
        } catch (error) {
            MILES.toast(error.message || "Could not reset demo.");
        } finally {
            isProcessing = false;
            resetBtn.disabled = false;
        }
    });

    // =========================================
    // INITIAL LOAD
    // =========================================

    refresh().catch(function () {
        MILES.toast("Could not load queue.");
    });
})();