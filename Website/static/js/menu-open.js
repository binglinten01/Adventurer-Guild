function toggleSidebar() {
    let sidebar = document.getElementById("sidebar");
    if (sidebar.style.left === "-250px") {
        sidebar.style.left = "0"; // Open sidebar
    } else {
        sidebar.style.left = "-250px"; // Close sidebar
    }
}
