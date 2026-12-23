(() => {
    function addVolumeControl(video, index) {
        const parent = video.parentElement;
        if (!parent || !video.controls || video.dataset.volumeControlReady === "true") return;

        video.dataset.volumeControlReady = "true";

        const shell = document.createElement("div");
        shell.className = "video-volume-shell";
        parent.insertBefore(shell, video);
        shell.appendChild(video);

        const widget = document.createElement("div");
        widget.className = "video-volume-widget";

        const panelId = `video-volume-panel-${index + 1}`;
        const sliderId = `video-volume-slider-${index + 1}`;
        widget.innerHTML = `
            <button class="video-volume-toggle" type="button" aria-label="Show volume controls"
                    aria-expanded="false" aria-controls="${panelId}" title="Adjust volume">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                     stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <path d="M11 5 6 9H3v6h3l5 4V5z"></path>
                    <path d="M15.5 8.5a5 5 0 0 1 0 7"></path>
                    <path d="M19 5a10 10 0 0 1 0 14"></path>
                </svg>
            </button>
            <div class="video-volume-panel" id="${panelId}" hidden>
                <label for="${sliderId}">Volume</label>
                <input id="${sliderId}" type="range" min="0" max="1" step="0.05" aria-label="Video volume">
                <output aria-live="polite"></output>
            </div>
        `;

        const toggle = widget.querySelector(".video-volume-toggle");
        const panel = widget.querySelector(".video-volume-panel");
        const slider = widget.querySelector('input[type="range"]');
        const output = widget.querySelector("output");
        slider.value = String(video.volume);

        function updateVolume() {
            slider.value = String(video.volume);
            output.value = video.muted ? "Muted" : `${Math.round(video.volume * 100)}%`;
            output.textContent = output.value;
        }

        toggle.addEventListener("click", () => {
            const expanded = toggle.getAttribute("aria-expanded") === "true";
            toggle.setAttribute("aria-expanded", String(!expanded));
            toggle.setAttribute("aria-label", expanded ? "Show volume controls" : "Hide volume controls");
            panel.hidden = expanded;
        });

        slider.addEventListener("input", () => {
            video.volume = Number(slider.value);
            if (video.muted && video.volume > 0) video.muted = false;
            updateVolume();
        });

        video.addEventListener("volumechange", updateVolume);
        const mediaFrame = video.closest(".work-card__media--video");
        video.addEventListener("play", () => mediaFrame?.classList.add("is-playing"));
        ["pause", "ended"].forEach((eventName) => {
            video.addEventListener(eventName, () => mediaFrame?.classList.remove("is-playing"));
        });
        document.addEventListener("keydown", (event) => {
            if (event.key === "Escape" && !panel.hidden) {
                panel.hidden = true;
                toggle.setAttribute("aria-expanded", "false");
                toggle.setAttribute("aria-label", "Show volume controls");
                toggle.focus();
            }
        });

        updateVolume();
        shell.appendChild(widget);
    }

    function initializeVideoVolumeControls() {
        document.querySelectorAll("video").forEach(addVolumeControl);
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", initializeVideoVolumeControls, { once: true });
    } else {
        initializeVideoVolumeControls();
    }
})();
