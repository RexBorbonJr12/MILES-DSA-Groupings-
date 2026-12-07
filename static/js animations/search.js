const dataElement = document.getElementById('search-visualization-data');
const arrayElement = document.getElementById('search-array');

if (dataElement && arrayElement) {
    const data = JSON.parse(dataElement.textContent);
    const values = data.values;
    const sourceLength = data.source_length;
    const steps = data.steps;
    const target = Number(data.target);
    const message = document.getElementById('search-step-message');
    const counter = document.getElementById('search-step-count');
    const playButton = document.getElementById('search-play');
    const stepButton = document.getElementById('search-step');
    const resetButton = document.getElementById('search-reset');
    const speedControl = document.getElementById('search-speed');
    let stepIndex = -1;
    let playbackTimer = null;

    function sourceIndexToBin(index) {
        if (sourceLength <= values.length) {
            return index;
        }
        return Math.min(values.length - 1, Math.round(index / (sourceLength - 1) * (values.length - 1)));
    }

    function targetBin() {
        if (sourceLength <= values.length) {
            return values.indexOf(target);
        }
        const exactIndex = values.indexOf(target);
        if (exactIndex >= 0) {
            return exactIndex;
        }
        const sourceIndex = target - 1;
        return sourceIndex >= 0 ? sourceIndexToBin(sourceIndex) : -1;
    }

    function renderArray(active = [], found = null) {
        arrayElement.replaceChildren();
        values.forEach((value, binIndex) => {
            const item = document.createElement('span');
            item.className = 'search-array-item';
            item.textContent = value;
            if (targetBin() === binIndex) {
                item.classList.add('is-target');
            }
            if (active.includes(binIndex)) {
                item.classList.add(found === null ? 'is-active' : 'is-checked');
            }
            if (found !== null && active.includes(binIndex)) {
                item.classList.add('is-found');
            }
            const label = document.createElement('small');
            if (sourceLength <= values.length) {
                label.textContent = binIndex;
            } else {
                const sourceIndex = Math.round(binIndex / (values.length - 1) * (sourceLength - 1));
                label.textContent = sourceIndex;
            }
            item.append(label);
            arrayElement.append(item);
        });
    }

    function stopPlayback() {
        if (playbackTimer !== null) {
            window.clearInterval(playbackTimer);
            playbackTimer = null;
        }
        playButton.textContent = 'Play';
    }

    function showStep(index) {
        const step = steps[index];
        stepIndex = index;
        const activeBins = step.active.map(sourceIndexToBin);
        renderArray([...new Set(activeBins)], step.found);
        message.textContent = step.message;
        counter.textContent = `Step ${index + 1} of ${steps.length}`;
        stepButton.disabled = index === steps.length - 1;
    }

    function resetAnimation() {
        stopPlayback();
        stepIndex = -1;
        renderArray();
        counter.textContent = 'Ready';
        message.textContent = 'Press Play or Step to follow the selected algorithm.';
        stepButton.disabled = false;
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
        return 1000 - Number(speedControl.value) * 160;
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

    renderArray();

    if (steps.length) {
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
