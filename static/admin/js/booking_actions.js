// Karunalayam Admin - Booking Quick Actions
// Handles delete confirmation for quick_actions column

function deleteBooking(id) {
    if (confirm('Are you sure you want to delete this booking? This action cannot be undone.')) {
        // Redirect to actual Django admin delete URL
        const deleteUrl = `/admin/core/booking/${id}/delete/`;
        window.location.href = deleteUrl;
    }
}

// Optional: Add any additional admin enhancements here
document.addEventListener('DOMContentLoaded', function() {
    console.log('Karunalayam Admin JS loaded');
});

