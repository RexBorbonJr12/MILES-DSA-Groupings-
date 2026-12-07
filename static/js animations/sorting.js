const dataElement = document.getElementById('sorting-visualization-data');
const chart = document.getElementById('sort-chart');

if (dataElement && chart) {
    const data = JSON.parse(dataElement.textContent);
    const initialValues = data.values;
    const steps = data.steps;
    const message = document.getElementById('sort-step-message');
    const counter = document.getElementById('sort-step-count');
    const playButton = document.getElementById('sort-play');
    const stepButton = document.getElementById('sort-step');
    const resetButton = document.getElementById('sort-reset');
    const speedControl = document.getElementById('sort-speed');
    let stepIndex = -1;
    let playbackTimer = null;

    function renderChart(values, active = []) {
        const maxMagnitude = Math.max(1, ...values.map(value => Math.abs(value)));
        chart.replaceChildren();

        const moon = document.createElement('span');
        moon.className = 'sort-moon';
        moon.setAttribute('aria-hidden', 'true');
        chart.append(moon);

        values.forEach((value, index) => {
            const column = document.createElement('div');
            column.className = 'sort-column';
            if (active.includes(index)) {
                column.classList.add('is-active');
            }

            const bar = document.createElement('div');
            bar.className = 'sort-bar';
            const barHeight = Math.max(52, Math.abs(value) / maxMagnitude * 190);
            bar.style.height = `${barHeight}px`;

            const windows = document.createElement('span');
            windows.className = 'sort-windows';
            const windowRows = Math.max(1, Math.floor((barHeight - 36) / 18));
            for (let row = 0; row < windowRows * 2; row += 1) {
                const windowPane = document.createElement('span');
                windowPane.className = 'sort-window';
                windows.append(windowPane);
            }

            const valueLabel = document.createElement('span');
            valueLabel.className = 'sort-value';
            valueLabel.textContent = value;
            bar.append(windows, valueLabel);

            const indexLabel = document.createElement('span');
            indexLabel.className = 'sort-index';
            indexLabel.textContent = index;
            if (index % 3 === 0) {
                const antenna = document.createElement('span');
                antenna.className = 'sort-antenna';
                antenna.setAttribute('aria-hidden', 'true');
                column.append(antenna);
            }
            column.append(bar, indexLabel);
            chart.append(column);
        });
    }

    function showStep(index) {
        const step = steps[index];
        stepIndex = index;
        renderChart(step.values, step.active);
        message.textContent = step.message;
        counter.textContent = `Step ${index + 1} of ${steps.length}`;
        stepButton.disabled = index === steps.length - 1;
    }

    function stopPlayback() {
        if (playbackTimer !== null) {
            window.clearInterval(playbackTimer);
            playbackTimer = null;
        }
        playButton.textContent = 'Play';
    }

    function advance() {
        if (stepIndex + 1 >= steps.length) {
            stopPlayback();
            return;
        }
        showStep(stepIndex + 1);
        if (stepIndex === steps.length - 1) {
            stopPlayback();
        }
    }

    function playbackDelay() {
        return 1100 - Number(speedControl.value) * 190;
    }

    function startPlayback() {
        if (playbackTimer !== null) {
            stopPlayback();
            return;
        }
        if (stepIndex >= steps.length - 1) {
            resetAnimation();
        }
        playButton.textContent = 'Pause';
        playbackTimer = window.setInterval(advance, playbackDelay());
        advance();
    }

    function resetAnimation() {
        stopPlayback();
        stepIndex = -1;
        renderChart(initialValues);
        counter.textContent = 'Ready';
        message.textContent = 'Press Play or Step to see each comparison and move.';
        stepButton.disabled = false;
    }

    renderChart(initialValues);

    if (data.animation_available) {
        playButton.addEventListener('click', startPlayback);
        stepButton.addEventListener('click', () => {
            stopPlayback();
            if (stepIndex >= steps.length - 1) {
                resetAnimation();
            }
            advance();
        });
        resetButton.addEventListener('click', resetAnimation);
        speedControl.addEventListener('input', () => {
            if (playbackTimer !== null) {
                window.clearInterval(playbackTimer);
                playbackTimer = window.setInterval(advance, playbackDelay());
            }
        });
    }
}
