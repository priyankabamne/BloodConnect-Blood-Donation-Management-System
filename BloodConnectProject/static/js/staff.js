document.addEventListener("DOMContentLoaded", function() {
    const menuItems = document.querySelectorAll('.sidebar li');
    const sections = document.querySelectorAll('.view-section');

    menuItems.forEach(item => {
        item.addEventListener('click', function() {
            menuItems.forEach(li => li.classList.remove('active'));
            this.classList.add('active');

            sections.forEach(sec => sec.classList.add('hidden'));
            const targetId = this.getAttribute('data-target');
            document.getElementById(targetId).classList.remove('hidden');
        });
    });
});

function updateTemp(unitId) {
    let newTemp = prompt(`Enter new temperature reading for ${unitId} (in °C):`);
    if (newTemp) {
        if (newTemp > 6) {
            alert(`WARNING: ${newTemp}°C is too high! Generating Temperature Alert to Manager.`);
        } else {
            alert(`Status updated. ${unitId} logged at ${newTemp}°C.`);
        }
    }
}
