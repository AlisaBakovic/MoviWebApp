(() => {
    const carousel = document.querySelector("[data-collection-carousel]");
    const previous = document.querySelector("[data-carousel-prev]");
    const next = document.querySelector("[data-carousel-next]");

    if (!carousel || !previous || !next) return;

    const updateControls = () => {
        const maxScroll = Math.max(0, carousel.scrollWidth - carousel.clientWidth);
        const canScroll = maxScroll > 1;
        previous.hidden = !canScroll;
        next.hidden = !canScroll;
        previous.disabled = !canScroll || carousel.scrollLeft <= 2;
        next.disabled = !canScroll || carousel.scrollLeft >= maxScroll - 2;
    };

    const move = (direction) => {
        const card = carousel.querySelector(".collection-card");
        const track = carousel.querySelector(".collection-track");
        if (!card || !track) return;

        const style = getComputedStyle(track);
        const gap = parseFloat(style.columnGap || style.gap) || 0;
        const maxScroll = Math.max(0, carousel.scrollWidth - carousel.clientWidth);
        const step = card.getBoundingClientRect().width + gap;
        const target = Math.max(0, Math.min(maxScroll, carousel.scrollLeft + direction * step));
        carousel.scrollTo({ left: target, behavior: "smooth" });
    };

    previous.addEventListener("click", (event) => { event.preventDefault(); move(-1); });
    next.addEventListener("click", (event) => { event.preventDefault(); move(1); });
    carousel.addEventListener("scroll", updateControls, { passive: true });
    window.addEventListener("resize", updateControls);
    updateControls();
})();
