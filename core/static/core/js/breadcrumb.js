(() => {
    const breadcrumb = document.querySelector(".site-breadcrumb");
    if (!breadcrumb) return;

    function updateStickyState() {
        const desktopNavbarOffset = 82;
        const stickyTop = window.matchMedia("(max-width: 850px)").matches
            ? 0
            : desktopNavbarOffset;

        const isStuck =
            breadcrumb.getBoundingClientRect().top <= stickyTop + 1;

        breadcrumb.classList.toggle("is-stuck", isStuck);
    }

    window.addEventListener("scroll", updateStickyState, { passive: true });
    window.addEventListener("resize", updateStickyState);
    updateStickyState();
})();