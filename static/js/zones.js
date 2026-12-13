
document.addEventListener("DOMContentLoaded", () => {
    const map = document.querySelector(".image-site-map");
    const mapImage = document.querySelector(".construction-map-image");
    const zoneCards = document.querySelectorAll(".zone-card");

    if (!map || !mapImage) return;

    // Add animated scan line
    const scanLine = document.createElement("div");
    scanLine.className = "zone-scan-line";
    map.appendChild(scanLine);

    // Add map status indicator
    const status = document.createElement("div");
    status.className = "zone-map-status";
    status.innerHTML = `
        <span class="zone-status-dot"></span>
        SCANNING SITE SECTORS
    `;
    map.appendChild(status);

    // Animate map image when it loads
    mapImage.addEventListener("load", () => {
        mapImage.classList.add("map-loaded");
    });

    if (mapImage.complete) {
        mapImage.classList.add("map-loaded");
    }

    // Interactive zone cards
    zoneCards.forEach((card, index) => {
        card.style.setProperty("--zone-delay", `${index * 120}ms`);
        card.classList.add("zone-card-reveal");

        card.addEventListener("mouseenter", () => {
            card.classList.add("zone-card-active");
        });

        card.addEventListener("mouseleave", () => {
            card.classList.remove("zone-card-active");
        });
    });

    // Subtle map movement on pointer position
    map.addEventListener("mousemove", (event) => {
        const rect = map.getBoundingClientRect();

        const x = (event.clientX - rect.left) / rect.width;
        const y = (event.clientY - rect.top) / rect.height;

        mapImage.style.transform =
            `scale(1.025) translate(${(0.5 - x) * 8}px, ${(0.5 - y) * 8}px)`;
    });

    map.addEventListener("mouseleave", () => {
        mapImage.style.transform = "";
    });
});
