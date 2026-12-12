document.addEventListener("DOMContentLoaded", () => {
    // 1. Dynamic Copyright Year
    const yearEl = document.getElementById("current-year");
    if (yearEl) {
        yearEl.textContent = new Date().getFullYear();
    }

    // 2. Load Projects Dynamically from Backend
    loadProjects();

    // 3. Handle Contact Form Submission
    const contactForm = document.getElementById("contact-form");
    if (contactForm) {
        contactForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const submitBtn = contactForm.querySelector(".send-message-btn");
            const originalHTML = submitBtn.innerHTML;
            submitBtn.innerHTML = "SENDING...";
            submitBtn.disabled = true;

            const payload = {
                name: document.getElementById("contact-name").value.trim(),
                phone: document.getElementById("contact-phone").value.trim(),
                email: document.getElementById("contact-email").value.trim(),
                subject: document.getElementById("contact-subject").value.trim(),
                message: document.getElementById("contact-message").value.trim(),
            };

            try {
                const res = await fetch("/api/contact", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload),
                });

                const data = await res.json();
                if (res.ok) {
                    alert(data.message);
                    contactForm.reset();
                } else {
                    alert("Please check your inputs and try again.");
                }
            } catch (err) {
                alert("Could not connect to server. Please try again later.");
            } finally {
                submitBtn.innerHTML = originalHTML;
                submitBtn.disabled = false;
            }
        });
    }
});

async function loadProjects() {
    const grid = document.querySelector(".projects-grid");
    if (!grid) return;

    try {
        const res = await fetch("/api/projects");
        if (!res.ok) return;
        const projects = await res.json();
        if (projects.length === 0) return;

        grid.innerHTML = projects
            .map(
                (p) => `
                <div class="project-card">
                    <div class="project-image">
                        <img src="${p.image_url}" alt="${p.title}">
                    </div>
                    <div class="project-content">
                        <h3>${p.title}</h3>
                        <p>${p.description}</p>
                        <div class="project-tech">
                            ${p.tech_stack.map((tech) => `<span>${tech.trim()}</span>`).join("")}
                        </div>
                        <div class="project-links">
                            <a href="${p.github_url}" target="_blank" rel="noopener noreferrer" class="project-link">GitHub →</a>
                            <a href="${p.live_url}" class="project-link">Live Dashboard →</a>
                        </div>
                    </div>
                </div>
            `
            )
            .join("");
    } catch (err) {
        console.log("Running in static mode; keeping HTML fallback projects.");
    }
}