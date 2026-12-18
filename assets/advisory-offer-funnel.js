(() => {
    const dialog = document.querySelector('.opt-in-dialog');
    const opener = document.querySelector('[data-open-optin]');
    const closer = document.querySelector('[data-close-optin]');
    if (!dialog || !opener || !closer) return;

    opener.addEventListener('click', () => {
        dialog.showModal();
        closer.focus();
    });
    closer.addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', (event) => {
        if (event.target === dialog) {
            const bounds = dialog.getBoundingClientRect();
            if (event.clientX < bounds.left || event.clientX > bounds.right ||
                event.clientY < bounds.top || event.clientY > bounds.bottom) {
                dialog.close();
            }
        }
    });
    dialog.addEventListener('close', () => opener.focus());
})();
