/* =========================================
   MILES DASHBOARD — LIVE DATA + ANIMATIONS
========================================= */

(function () {
    "use strict";

    const prefersReducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    /* -------------------------------------
       NUMBER ANIMATION
    ------------------------------------- */

    function animateNumber(element, target, duration = 1000) {
        if (!element || !Number.isFinite(Number(target))) {
            return;
        }

        const finalValue = Number(target);

        if (prefersReducedMotion || duration <= 0) {
            element.textContent = finalValue;
            return;
        }

        const startTime = performance.now();

        function update(currentTime) {
            const progress = Math.min(
                (currentTime - startTime) / duration,
                1
            );

            const eased = 1 - Math.pow(1 - progress, 3);
            const currentValue = Math.round(finalValue * eased);

            element.textContent = currentValue;

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    }

    function animateTextNode(element, target, duration = 1000) {
        if (!element || !Number.isFinite(Number(target))) {
            return;
        }

        const textNode = Array.from(element.childNodes).find(
            node => node.nodeType === Node.TEXT_NODE
        );

        if (!textNode) {
            return;
        }

        animateNumber(
            {
                set textContent(value) {
                    textNode.textContent = value;
                }
            },
            target,
            duration
        );
    }

    /* -------------------------------------
       DASHBOARD STATISTICS
    ------------------------------------- */

    function animateDashboardStats() {
        const airIndex = document.querySelector(
            ".stat-card:nth-child(1) strong"
        );

        if (airIndex) {
            animateTextNode(airIndex, 48, 1200);
        }

        const monitoredZones = document.querySelector(
            ".stat-card:nth-child(3) strong"
        );

        if (monitoredZones) {
            animateTextNode(monitoredZones, 3, 900);
        }

        const alertsToday = document.querySelector(
            ".stat-card:nth-child(4) strong"
        );

        if (alertsToday) {
            const value = parseInt(
                alertsToday.textContent,
                10
            );

            if (Number.isFinite(value)) {
                animateTextNode(alertsToday, value, 1100);
            }
        }
    }

    /* -------------------------------------
       AIR QUALITY RING
    ------------------------------------- */

    function animateQualityRing() {
        const ring = document.querySelector(".quality-ring");
        const valueElement = ring?.querySelector("strong");

        if (!ring || !valueElement) {
            return;
        }

        const target = 72;

        function setRing(value) {
            ring.style.background = `
                conic-gradient(
                    var(--green) 0 ${value}%,
                    #333020 ${value}% 100%
                )
            `;

            const textNode = Array.from(
                valueElement.childNodes
            ).find(node => node.nodeType === Node.TEXT_NODE);

            if (textNode) {
                textNode.textContent = value;
            }
        }

        if (prefersReducedMotion) {
            setRing(target);
            return;
        }

        let startTime = null;
        const duration = 1400;

        function updateRing(currentTime) {
            if (!startTime) {
                startTime = currentTime;
            }

            const progress = Math.min(
                (currentTime - startTime) / duration,
                1
            );

            const eased = 1 - Math.pow(1 - progress, 3);
            const currentValue = Math.round(target * eased);

            setRing(currentValue);

            if (progress < 1) {
                requestAnimationFrame(updateRing);
            }
        }

        requestAnimationFrame(updateRing);
    }

    /* -------------------------------------
       QUEUE VISUALIZATION
    ------------------------------------- */

    function renderDashboardQueue(alerts) {
        const stage = document.getElementById(
            "dashboard-queue"
        );

        if (!stage) {
            return;
        }

        const visibleAlerts = alerts.slice(0, 3);

        let queueHTML = `
            <div class="queue-end front-end">
                FRONT
            </div>
        `;

        if (visibleAlerts.length === 0) {
            queueHTML += `
                <div class="queue-empty">
                    NO PENDING ALERTS
                </div>
            `;
        } else {
            visibleAlerts.forEach((alert, index) => {
                const classification = MILES.escape(
                    (alert.classification || "Unknown").toUpperCase()
                );

                const zone = MILES.escape(
                    (alert.zone || "Zone").split("—")[0].trim()
                );

                const alertId = MILES.escape(alert.id);
                const timestamp = MILES.escape(
                    alert.timestamp || ""
                );

                queueHTML += `
                    <div
                        class="queue-node queue-enter
                        ${MILES.className(alert.classification)}"
                        style="--queue-index: ${index}"
                    >
                        <small>#${alertId}</small>
                        <b>${classification}</b>
                        <span>${zone}</span>
                        <time>${timestamp}</time>
                    </div>
                `;

                if (index < visibleAlerts.length - 1) {
                    queueHTML += `
                        <div class="queue-arrow">›</div>
                    `;
                }
            });
        }

        queueHTML += `
            <div class="queue-end rear-end">
                REAR
            </div>
        `;

        stage.innerHTML = queueHTML;
    }

    /* -------------------------------------
       LATEST ALERT PANEL
    ------------------------------------- */

    function renderLatestAlert(pending, history) {
        const panel = document.querySelector(".latest-panel");

        if (!panel) {
            return;
        }

        // Most recently processed alert, otherwise
        // the newest pending alert.
        const latestAlert =
            history[0] ||
            pending[pending.length - 1];

        if (!latestAlert) {
            const heading = panel.querySelector(
                ".latest-body h3"
            );

            const zoneLabel = panel.querySelector(
                ".latest-body small"
            );

            const description = panel.querySelector(
                ".latest-body p"
            );

            const remark = panel.querySelector(
                ".remark-box p"
            );

            const tag = panel.querySelector(".alert-tag");

            if (heading) {
                heading.textContent = "No Alerts Yet";
            }

            if (zoneLabel) {
                zoneLabel.textContent = "NO RECENT RECORD";
            }

            if (description) {
                description.textContent =
                    "New alert records will appear here.";
            }

            if (remark) {
                remark.textContent =
                    "The dashboard is waiting for an alert record.";
            }

            if (tag) {
                tag.textContent = "NO ALERT";
            }

            return;
        }

        const classification =
            latestAlert.classification || "Unknown";

        const zone = latestAlert.zone || "Unknown Zone";

        const alertId = latestAlert.id || "—";

        const zoneLabel = panel.querySelector(
            ".latest-body small"
        );

        const heading = panel.querySelector(
            ".latest-body h3"
        );

        const description = panel.querySelector(
            ".latest-body p"
        );

        const remark = panel.querySelector(
            ".remark-box p"
        );

        const tag = panel.querySelector(".alert-tag");

        if (zoneLabel) {
            zoneLabel.textContent = zone.toUpperCase();
        }

        if (heading) {
            heading.textContent = `Alert #${alertId}`;
        }

        if (description) {
            description.textContent =
                `Classification: ${classification}`;
        }

        if (remark) {
            remark.textContent =
                latestAlert.remark ||
                "Review this alert according to site safety procedures.";
        }

        if (tag) {
            tag.textContent = classification.toUpperCase();

            tag.classList.remove(
                "high",
                "moderate",
                "low"
            );

            tag.classList.add(
                MILES.className(classification)
            );
        }
    }

    /* -------------------------------------
       LOAD DATA FROM FLASK API
    ------------------------------------- */

    async function loadDashboardAlerts() {
        try {
            const data = await MILES.getAlerts();

            const pending = data.pending || [];
            const history = data.history || [];

            const pendingCount = document.getElementById(
                "pending-count"
            );

            if (pendingCount) {
                animateTextNode(
                    pendingCount,
                    Number(data.count) || pending.length,
                    900
                );
            }

            renderDashboardQueue(pending);
            renderLatestAlert(pending, history);

        } catch (error) {
            console.warn(
                "Unable to load dashboard alerts:",
                error
            );
        }
    }

    /* -------------------------------------
       INITIALIZE DASHBOARD
    ------------------------------------- */

    function startDashboard() {
        animateDashboardStats();
        animateQualityRing();
        loadDashboardAlerts();
    }

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded",
            startDashboard
        );
    } else {
        startDashboard();
    }
})();