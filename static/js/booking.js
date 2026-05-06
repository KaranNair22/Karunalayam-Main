// Karunalayam Booking AJAX Handler + Popups
// For booking.html

document.addEventListener('DOMContentLoaded', function() {
    const form = document.querySelector('form[method="POST"]');
    if (form) {
        form.addEventListener('submit', handleBookingSubmit);
    }
});

function handleBookingSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const submitBtn = document.getElementById('submitBtn');
    
    // Disable button + show loading
    const originalText = submitBtn.textContent;
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Booking...';
    
    fetch('/booking/', {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        showPopup(data.status, data.message || 'Unknown error');
        if (data.status === 'success') {
            // Clear selections
            document.querySelectorAll('.slot-checkbox').forEach(cb => cb.checked = false);
            document.querySelectorAll('.time-slot').forEach(slot => slot.classList.remove('selected'));
            updateSubmitButton();
            // Auto redirect to dashboard after 3s if logged in, else home
            // Always redirect to dashboard after successful booking (logged flow)
            setTimeout(() => {
                window.location.href = '/dashboard/';
            }, 3000);
        }
    })
    .catch(error => {
        showPopup('error', 'Booking failed. Please try again.');
        console.error('Error:', error);
    })
    .finally(() => {
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
    });
}

function showPopup(status, message) {
    // Remove existing popups
    const existing = document.getElementById('bookingPopup');
    if (existing) existing.remove();
    
    const popup = document.createElement('div');
    popup.id = 'bookingPopup';
    popup.className = `booking-popup ${status}`;
    popup.innerHTML = `
        <div class="popup-overlay" onclick="closeBookingPopup()">
            <div class="popup-content" onclick="event.stopPropagation()">
                <div class="popup-icon">
                    ${status === 'success' ? '<i class="fas fa-check-circle"></i>' : 
                      status === 'fail' ? '<i class="fas fa-exclamation-triangle"></i>' : 
                      '<i class="fas fa-times-circle"></i>'}
                </div>
                <h2>${status === 'success' ? 'Booking Confirmed!' : 
                     status === 'fail' ? 'Slots Already Booked' : 'Error'}</h2>
                <p>${message}</p>
                <button class="popup-btn" onclick="closeBookingPopup()">OK</button>
            </div>
        </div>
    `;
    document.body.appendChild(popup);
    
    // Auto close fail after 4s, success 6s
    setTimeout(closeBookingPopup, status === 'success' ? 6000 : 4000);
}

function closeBookingPopup() {
    const popup = document.getElementById('bookingPopup');
    if (popup) popup.remove();
}

// Keep existing toggle/update functions available
function toggleSlot(slotElement, timeValue) {
    const checkbox = slotElement.querySelector('.slot-checkbox');
    checkbox.checked = !checkbox.checked;
    if (checkbox.checked) {
        slotElement.classList.add('selected');
    } else {
        slotElement.classList.remove('selected');
    }
    updateSubmitButton();
}

function updateSubmitButton() {
    const checkboxes = document.querySelectorAll('.slot-checkbox:checked');
    const count = checkboxes.length;
    const submitBtn = document.getElementById('submitBtn');
    submitBtn.textContent = `Book Selected Slots (${count})`;
    submitBtn.disabled = count === 0;
}
