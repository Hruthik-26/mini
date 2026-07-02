document.addEventListener('DOMContentLoaded', function() {
    // 1. Mobile Sidebar Toggle
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('sidebar');
    
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function(e) {
            e.stopPropagation();
            sidebar.classList.toggle('show');
        });
        
        // Close sidebar when clicking outside of it on mobile
        document.addEventListener('click', function(event) {
            const isClickInside = sidebar.contains(event.target) || sidebarToggle.contains(event.target);
            if (!isClickInside && sidebar.classList.contains('show')) {
                sidebar.classList.remove('show');
            }
        });
    }

    // 2. Instant Search Table Filtering (Client-side keyup)
    const searchInput = document.getElementById('employeeSearchInput');
    const employeeTable = document.getElementById('employeeTable');
    
    if (searchInput && employeeTable) {
        const rows = employeeTable.querySelectorAll('tbody tr');
        
        searchInput.addEventListener('keyup', function() {
            const query = searchInput.value.toLowerCase().trim();
            
            rows.forEach(row => {
                const textContent = row.textContent.toLowerCase();
                if (textContent.includes(query)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }

    // 3. Dynamic Deletion Modal Configuration
    const deleteModal = document.getElementById('deleteConfirmModal');
    if (deleteModal) {
        deleteModal.addEventListener('show.bs.modal', function(event) {
            // Button that triggered the modal
            const button = event.relatedTarget;
            // Extract info from data-bs-* attributes
            const employeeId = button.getAttribute('data-bs-empid');
            const employeeName = button.getAttribute('data-bs-empname');
            const deleteUrl = button.getAttribute('data-bs-deleteurl');
            
            // Update the modal's content
            const modalBodySpan = deleteModal.querySelector('#deleteModalEmployeeName');
            const deleteForm = deleteModal.querySelector('#deleteConfirmForm');
            
            if (modalBodySpan) {
                modalBodySpan.textContent = `${employeeName} (${employeeId})`;
            }
            if (deleteForm) {
                deleteForm.setAttribute('action', deleteUrl);
            }
        });
    }

    // 4. Auto-dismiss Toast Alerts
    const alertToasts = document.querySelectorAll('.toast');
    if (alertToasts.length > 0) {
        alertToasts.forEach(toastEl => {
            // Bootstrap Toast API
            const bsToast = new bootstrap.Toast(toastEl, {
                autohide: true,
                delay: 4000
            });
            bsToast.show();
        });
    }
});
