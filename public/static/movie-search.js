(() => {
    const form = document.querySelector("[data-omdb-search]");
    const notice = document.querySelector("[data-api-notice]");
    const closeButton = document.querySelector("[data-api-notice-close]");
    const continueButton = document.querySelector("[data-api-notice-continue]");

    if (!form || !notice || !closeButton || !continueButton) return;

    let confirmed = false;

    form.addEventListener("submit", (event) => {
        if (confirmed) return;

        event.preventDefault();
        notice.showModal();
    });

    closeButton.addEventListener("click", () => notice.close());
    continueButton.addEventListener("click", () => {
        confirmed = true;
        notice.close();
        form.requestSubmit();
    });
})();
