document.addEventListener("DOMContentLoaded", () => {
    const passwords = document.querySelectorAll(
        'form input[type="password"]'
    );

    const eye = `
        <svg width="20" height="20" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="2"
            stroke-linecap="round" stroke-linejoin="round"
            aria-hidden="true">
            <path d="M2 12s3.6-8 10-8 10 8 10 8-3.6 8-10 8-10-8-10-8Z"/>
            <circle cx="12" cy="12" r="3"/>
        </svg>`;

    const eyeOff = `
        <svg width="20" height="20" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" stroke-width="2"
            stroke-linecap="round" stroke-linejoin="round"
            aria-hidden="true">
            <path d="M3 3l18 18"/>
            <path d="M10.5 4.2A11 11 0 0 1 12 4c6.4 0 10 8 10 8a17 17 0 0 1-3 4"/>
            <path d="M6 6C3.5 8.5 2 12 2 12s3.6 8 10 8a10 10 0 0 0 5-1.5"/>
        </svg>`;

    passwords.forEach((input) => {
        const wrapper = document.createElement("div");
        wrapper.className = "password-wrapper";

        input.parentNode.insertBefore(wrapper, input);
        wrapper.appendChild(input);

        const toggle = document.createElement("button");

        toggle.type = "button";
        toggle.className = "password-toggle";
        toggle.innerHTML = eye;
        toggle.setAttribute("aria-label", "Show password");
        toggle.title = "Show password";

        if (input.id) {
            toggle.setAttribute("aria-controls", input.id);
        }

        wrapper.appendChild(toggle);

        toggle.addEventListener("click", () => {
            const isHidden = input.type === "password";

            input.type = isHidden ? "text" : "password";

            toggle.innerHTML = isHidden ? eyeOff : eye;

            const label = isHidden
                ? "Hide password"
                : "Show password";

            toggle.setAttribute("aria-label", label);
            toggle.title = label;
        });
    });
});