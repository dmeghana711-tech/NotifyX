
document.addEventListener("DOMContentLoaded", function () {

    // THEME
    const themeButton = document.getElementById("themeToggle");
    const settingsButton = document.getElementById("settingsThemeToggle");

    function applyTheme(theme) {
        document.body.classList.toggle("dark-theme", theme === "dark");

        if (themeButton) {
            themeButton.textContent = theme === "dark" ? "☀" : "☾";
        }
    }

    applyTheme(localStorage.getItem("notifyx-theme") || "light");

    function toggleTheme() {
        const isDark = document.body.classList.contains("dark-theme");
        const nextTheme = isDark ? "light" : "dark";

        localStorage.setItem("notifyx-theme", nextTheme);
        applyTheme(nextTheme);
    }

    if (themeButton) {
        themeButton.addEventListener("click", toggleTheme);
    }

    if (settingsButton) {
        settingsButton.addEventListener("click", toggleTheme);
    }

    // MOBILE SIDEBAR
    const mobileButton = document.getElementById("mobileMenu");
    const sidebar = document.getElementById("sidebar");

    if (mobileButton && sidebar) {
        mobileButton.addEventListener("click", function () {
            sidebar.classList.toggle("open");
        });
    }

    // HISTORY SEARCH AND FILTERS
    const search = document.getElementById("historySearch");
    const statusFilter = document.getElementById("statusFilter");
    const priorityFilter = document.getElementById("priorityFilter");
    const table = document.getElementById("historyTable");

    function filterHistory() {
        if (!table) return;

        const searchValue = search.value.toLowerCase();
        const statusValue = statusFilter.value.toLowerCase();
        const priorityValue = priorityFilter.value.toLowerCase();

        const rows = table.querySelectorAll("tbody tr");

        rows.forEach(function (row) {
            const text = row.textContent.toLowerCase();
            const status = row.cells[3]?.textContent.trim().toLowerCase() || "";
            const priority = row.cells[1]?.textContent.trim().toLowerCase() || "";

            const matchesSearch = text.includes(searchValue);
            const matchesStatus = !statusValue || status === statusValue;
            const matchesPriority = !priorityValue || priority === priorityValue;

            row.style.display =
                matchesSearch && matchesStatus && matchesPriority
                    ? ""
                    : "none";
        });
    }

    if (search) search.addEventListener("input", filterHistory);
    if (statusFilter) statusFilter.addEventListener("change", filterHistory);
    if (priorityFilter) priorityFilter.addEventListener("change", filterHistory);

});
