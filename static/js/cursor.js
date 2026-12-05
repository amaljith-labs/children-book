(function () {
    // Real mouse only, and respect reduced motion
    if (!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const dot  = document.querySelector('.cursor-dot');
    const ring = document.querySelector('.cursor-ring');
    if (!dot || !ring) return;

    document.body.classList.add('has-custom-cursor');

    let mouseX = 0, mouseY = 0;
    let ringX = 0, ringY = 0;
    let running = false;
    let seen = false;

    // One frame loop that stops by itself once the ring has caught up,
    // so nothing runs while the mouse is still (saves CPU and battery).
    function frame() {
        ringX += (mouseX - ringX) * 0.18;
        ringY += (mouseY - ringY) * 0.18;

        dot.style.transform  = `translate3d(${mouseX}px, ${mouseY}px, 0)`;
        ring.style.transform = `translate3d(${ringX}px, ${ringY}px, 0)`;

        if (Math.abs(mouseX - ringX) > 0.1 || Math.abs(mouseY - ringY) > 0.1) {
            requestAnimationFrame(frame);
        } else {
            running = false;
        }
    }

    function start() {
        if (running) return;
        running = true;
        requestAnimationFrame(frame);
    }

    // Passive: tells the browser this handler never blocks scrolling
    document.addEventListener('pointermove', (e) => {
        if (e.pointerType !== 'mouse') return;
        mouseX = e.clientX;
        mouseY = e.clientY;
        if (!seen) {                       // first move: no ring flying in from the corner
            ringX = mouseX;
            ringY = mouseY;
            seen = true;
        }
        start();
    }, { passive: true });

    // Grow on interactive elements
    const hoverTargets = 'a, button, .btn, [role="button"], [role="tab"], label, summary';
    let hovering = false;

    document.addEventListener('pointerover', (e) => {
        const on = !!e.target.closest(hoverTargets);
        if (on === hovering) return;       // only touch the DOM when the state changes
        hovering = on;
        ring.classList.toggle('is-hover', on);
        dot.classList.toggle('is-hover', on);
    }, { passive: true });

    document.addEventListener('pointerdown', () => ring.classList.add('is-down'), { passive: true });
    document.addEventListener('pointerup',   () => ring.classList.remove('is-down'), { passive: true });

    // Hide when the mouse leaves the window
    const root = document.documentElement;
    root.addEventListener('mouseleave', () => {
        dot.style.opacity = '0';
        ring.style.opacity = '0';
    });
    root.addEventListener('mouseenter', () => {
        dot.style.opacity = '';
        ring.style.opacity = '';
    });
})();
