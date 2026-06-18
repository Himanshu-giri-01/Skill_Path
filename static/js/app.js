const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function animateCounts() {
    if (prefersReducedMotion) return;
    document.querySelectorAll("[data-count]").forEach((el) => {
        const target = Number(el.dataset.count || "0");
        const duration = 700;
        const start = performance.now();
        const step = (now) => {
            const progress = Math.min((now - start) / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            el.textContent = Math.round(target * eased).toLocaleString();
            if (progress < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
    });
}

function initParticles() {
    const canvas = document.querySelector("[data-particles]");
    if (!canvas || prefersReducedMotion) return;
    const ctx = canvas.getContext("2d");
    const particles = [];
    const count = 44;

    function resize() {
        const rect = canvas.getBoundingClientRect();
        const scale = window.devicePixelRatio || 1;
        canvas.width = Math.floor(rect.width * scale);
        canvas.height = Math.floor(rect.height * scale);
        ctx.setTransform(scale, 0, 0, scale, 0, 0);
    }

    function seed() {
        particles.length = 0;
        const rect = canvas.getBoundingClientRect();
        for (let i = 0; i < count; i += 1) {
            particles.push({
                x: Math.random() * rect.width,
                y: Math.random() * rect.height,
                r: 1 + Math.random() * 2.2,
                vx: -0.22 + Math.random() * 0.44,
                vy: -0.18 + Math.random() * 0.36,
                hue: i % 3,
            });
        }
    }

    function color(index) {
        const styles = getComputedStyle(document.documentElement);
        return [styles.getPropertyValue("--accent"), styles.getPropertyValue("--accent-2"), styles.getPropertyValue("--accent-3")][index].trim();
    }

    function draw() {
        const rect = canvas.getBoundingClientRect();
        ctx.clearRect(0, 0, rect.width, rect.height);
        particles.forEach((particle) => {
            particle.x += particle.vx;
            particle.y += particle.vy;
            if (particle.x < 0 || particle.x > rect.width) particle.vx *= -1;
            if (particle.y < 0 || particle.y > rect.height) particle.vy *= -1;
            ctx.beginPath();
            ctx.arc(particle.x, particle.y, particle.r, 0, Math.PI * 2);
            ctx.fillStyle = color(particle.hue);
            ctx.globalAlpha = 0.42;
            ctx.fill();
        });
        ctx.globalAlpha = 1;
        requestAnimationFrame(draw);
    }

    resize();
    seed();
    draw();
    window.addEventListener("resize", () => {
        resize();
        seed();
    });
}

document.addEventListener("DOMContentLoaded", () => {
    animateCounts();
    initParticles();
});
