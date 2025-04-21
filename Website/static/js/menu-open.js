function toggleSidebar() {
    const sidebar = document.getElementById('mobile-sidebar');
    const mainContent = document.getElementById('main-content');
    if (sidebar && mainContent) {
        sidebar.classList.toggle('active');
        mainContent.classList.toggle('blurred');
    } else {
        console.error("Sidebar or Main Content element not found!");
    }
}