document.addEventListener("DOMContentLoaded", function() {
    const menuItems = document.querySelectorAll('.sidebar li');
    const sections = document.querySelectorAll('.view-section');

    menuItems.forEach(item => {
        item.addEventListener('click', function() {
            const targetId = this.getAttribute('data-target');
            if (!targetId) return;

            menuItems.forEach(li => li.classList.remove('active'));
            this.classList.add('active');

            sections.forEach(sec => sec.classList.add('hidden'));
            document.getElementById(targetId).classList.remove('hidden');
        });
    });

    const generateReportBtn = document.getElementById('generateReportBtn');
    const reportPreview = document.getElementById('reportPreview');

    if (generateReportBtn) {
        generateReportBtn.addEventListener('click', function() {
            const reportType = document.getElementById('reportType').options[document.getElementById('reportType').selectedIndex].text;
            generateReportBtn.textContent = "Generating...";
            generateReportBtn.disabled = true;

            setTimeout(() => {
                reportPreview.classList.remove('hidden');
                generateReportBtn.textContent = "Generate Analytics Report";
                generateReportBtn.disabled = false;
                alert(`${reportType} successfully generated from the database.`);
            }, 600);
        });
    }
});
