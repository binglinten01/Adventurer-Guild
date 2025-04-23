// Auto-close flash messages after 5 seconds (5000ms)
    setTimeout(() => {
      const alerts = document.querySelectorAll('.alert');
      alerts.forEach(alert => {
        // Bootstrap 5 uses .fade and .show classes to handle visibility
        alert.classList.remove('show');
        alert.classList.add('hide');

        // Fully remove from DOM after fade-out (optional)
        setTimeout(() => alert.remove(), 500);
      });
    }, 5000);
