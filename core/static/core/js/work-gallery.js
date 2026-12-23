(() => {
    const viewer = document.querySelector(".work-media-viewer");
    const content = viewer?.querySelector(".work-media-viewer__content");
    const closeButton = viewer?.querySelector(".work-media-viewer__close");
    if (!viewer || !content || !closeButton) return;

    function openVideo(frame) {
        const preview = frame.querySelector("video");
        const source = preview?.querySelector("source");
        if (!preview || !source) return;

        content.replaceChildren();
        const video = document.createElement("video");
        video.controls = true;
        video.autoplay = true;
        video.playsInline = true;
        video.preload = "metadata";
        if (preview.poster) video.poster = preview.poster;
        const fullSource = document.createElement("source");
        fullSource.src = source.src;
        fullSource.type = source.type;
        video.append(fullSource);
        content.append(video);
        viewer.showModal();
        video.play().catch(() => {});
    }

    document.querySelectorAll("[data-gallery-open='image']").forEach((button) => {
        button.addEventListener("click", () => {
            content.replaceChildren();
            const image = document.createElement("img");
            image.src = button.dataset.src;
            image.alt = button.dataset.alt || "Gallery photo";
            content.append(image);
            viewer.showModal();
        });
    });

    document.querySelectorAll("[data-video-open]").forEach((frame) => {
        frame.addEventListener("click", () => openVideo(frame));
        frame.addEventListener("keydown", (event) => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                openVideo(frame);
            }
        });
    });

    function closeViewer() {
        const video = content.querySelector("video");
        if (video) video.pause();
        viewer.close();
        content.replaceChildren();
    }

    closeButton.addEventListener("click", closeViewer);
    viewer.addEventListener("click", (event) => {
        if (event.target === viewer) closeViewer();
    });
    viewer.addEventListener("close", () => content.replaceChildren());
})();
