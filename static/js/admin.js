document.addEventListener("DOMContentLoaded", function () {
    const searchInput = document.getElementById("adminSearch");
    const table = document.getElementById("recordsTable");

    if (searchInput && table) {
        searchInput.addEventListener("keyup", function () {
            const filter = this.value.toLowerCase();
            const rows = table.querySelectorAll("tbody tr");

            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(filter) ? "" : "none";
            });
        });
    }
});
