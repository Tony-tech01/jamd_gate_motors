document.addEventListener("DOMContentLoaded", function () {
    const navbar = document.getElementById("siteNavbar");
    const menuToggle = document.getElementById("menuToggle");
    const navLinks = document.getElementById("navLinks");

    if (!navbar) return;

    // Update navbar appearance on scroll
    function updateNavbar() {
        navbar.classList.toggle("scrolled", window.scrollY > 30);
    }

    updateNavbar();

    window.addEventListener("scroll", updateNavbar, {
        passive: true
    });

    if (!menuToggle || !navLinks) return;

    // Close mobile navigation
    function closeMenu() {
        navLinks.classList.remove("show");
        menuToggle.classList.remove("active");
        navbar.classList.remove("menu-open");

        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.setAttribute("aria-label", "Open navigation menu");
    }

    // Toggle mobile navigation
    menuToggle.addEventListener("click", function () {
        const isOpen = navLinks.classList.toggle("show");

        menuToggle.classList.toggle("active", isOpen);
        navbar.classList.toggle("menu-open", isOpen);

        menuToggle.setAttribute("aria-expanded", String(isOpen));
        menuToggle.setAttribute(
            "aria-label",
            isOpen ? "Close navigation menu" : "Open navigation menu"
        );
    });

    // Close after selecting a link
    navLinks.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", closeMenu);
    });

    // Close with Escape
    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            closeMenu();
        }
    });

    // Reset menu when switching to desktop
    window.addEventListener("resize", function () {
        if (window.innerWidth > 850) {
            closeMenu();
        }
    });

    // Highlight active nav link based on current URL or homepage scroll section
    const navLinkItems = Array.from(navLinks.querySelectorAll(".nav-link"));

    function setActiveNav(matchHref) {
        navLinkItems.forEach(function (link) {
            const href = link.getAttribute("href") || "";
            link.classList.toggle("is-active", href === matchHref);
        });
    }

    const currentPath = window.location.pathname;
    const sections = ["services", "equipment", "work"]
        .map(function (id) { return document.getElementById(id); })
        .filter(Boolean);

    if (sections.length > 0 && currentPath === "/") {
        function updateActiveSection() {
            const scrollPos = window.scrollY + 160;
            let activeHash = "";

            sections.forEach(function (sec) {
                if (scrollPos >= sec.offsetTop) {
                    activeHash = "/#" + sec.id;
                }
            });

            setActiveNav(activeHash || "/");
        }

        updateActiveSection();
        window.addEventListener("scroll", updateActiveSection, { passive: true });
    } else if (currentPath.startsWith("/equipment")) {
        setActiveNav("/#equipment");
    } else if (currentPath.startsWith("/services") || currentPath.startsWith("/service-request")) {
        setActiveNav("/#services");
    }
});