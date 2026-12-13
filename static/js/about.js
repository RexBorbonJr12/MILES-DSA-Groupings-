
/* =========================================
   MILES ABOUT PAGE — INTERACTIONS
========================================= */

(function () {
    "use strict";

    const reduceMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    function initializeReveal() {
        const elements = document.querySelectorAll(
            ".about-hero, " +
            ".about-section, " +
            ".about-feature-card, " +
            ".about-info-card, " +
            ".about-prototype, " +
            ".about-page-footer"
        );

        elements.forEach((element, index) => {
            element.classList.add("about-reveal");

            // Small stagger effect
            if (element.classList.contains("about-feature-card")) {
                element.style.transitionDelay =
                    `${(index % 3) * 100}ms`;
            }
        });

        if (reduceMotion || !("IntersectionObserver" in window)) {
            elements.forEach(element => {
                element.classList.add("is-visible");
            });

            return;
        }

        const observer = new IntersectionObserver(
            entries => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        observer.unobserve(entry.target);
                    }
                });
            },
            {
                threshold: 0.12,
                rootMargin: "0px 0px -35px 0px"
            }
        );

        elements.forEach(element => {
            observer.observe(element);
        });
    }

    function initializeFifoFlow() {
        const nodes = document.querySelectorAll(
            ".fifo-about-node"
        );

        nodes.forEach((node, index) => {
            node.style.setProperty(
                "--fifo-delay",
                `${index * 0.35}s`
            );
        });
    }

    function initializeAboutPage() {
        initializeReveal();
        initializeFifoFlow();
    }

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded",
            initializeAboutPage
        );
    } else {
        initializeAboutPage();
    }
})();
