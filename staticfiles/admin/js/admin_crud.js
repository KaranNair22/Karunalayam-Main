// Karunalayam Custom Admin - Full CRUD Operations
// Handles Create, Read, Update, Delete for Bookings and Donations via AJAX + Modals

document.addEventListener('DOMContentLoaded', function() {
    console.log('Admin CRUD JS loaded');

    // Elements
    const bookingsTable = document.querySelector('#bookings-table tbody');
    const donationsTable = document.querySelector('#donations-table tbody');
    const bookingsCount = document.querySelector('[data-bookings-count]');
    const donationsCount = document.querySelector('[data-donations-count]');

    // Modal refs (will be added to HTML)
    const modals = {
        bookingCreate: document.getElementById('bookingCreateModal'),
        bookingEdit: document.getElementById('bookingEditModal'),
        donationCreate: document.getElementById('donationCreateModal'),
        donationEdit: document.getElementById('donationEditModal')
    };

    // Open modals
    window.openModal = function(modalId) {
        modals[modalId]?.classList.remove('hidden');
        document.body.classList.add('modal-open');
    };

    // Close modals
    window.closeModal = function(modalId) {
        modals[modalId]?.classList.add('hidden');
        document.body.classList.remove('modal-open');
    };

    // Universal close
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('modal-overlay') || e.target.classList.contains('modal-close')) {
            const modalId = e.target.closest('.modal-container').dataset.modal;
            closeModal(modalId);
        }
    });

    // AJAX Helpers
    async function apiCall(endpoint, options = {}) {
        try {
            const response = await fetch(endpoint, {
                ...options,
                headers: {
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest',
                    ...options.headers
                }
            });
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            return {success: false, message: 'Network error'};
        }
    }

    // Refresh Tables
    async function refreshTables() {
        const data = await apiCall('/admin_main/?format=json');
        if (data.bookings) updateBookingsTable(data.bookings);
        if (data.donations) updateDonationsTable(data.donations);
        if (bookingsCount) bookingsCount.textContent = data.bookings?.length || 0;
        if (donationsCount) donationsCount.textContent = data.donations?.length || 0;
    }

    function updateBookingsTable(bookings) {
        if (!bookingsTable || bookings.length === 0) return;
        bookingsTable.innerHTML = bookings.map(booking => `
            <tr>
                <td class="date-display">${new Date(booking.date).toLocaleDateString()}</td>
                <td class="date-display">${new Date('2000-01-01T' + booking.time).toLocaleTimeString([], {hour: 'numeric', minute:'2-digit'})}</td>
                <td><span class="status-booked">BOOKED</span></td>
                <td>
                    <button onclick="editBooking(${booking.id}, '${booking.date}', '${booking.time}')" class="btn-edit" title="Edit">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button onclick="deleteBooking(${booking.id})" class="btn-delete" title="Delete">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    }

    function updateDonationsTable(donations) {
        if (!donationsTable || donations.length === 0) return;
        donationsTable.innerHTML = donations.map(donation => `
            <tr>
                <td>${donation.name || 'N/A'}</td>
                <td><span class="amount-display">₹${parseFloat(donation.amount).toFixed(2)}</span></td>
                <td><span class="method-${donation.method?.toLowerCase()}">${donation.method || 'N/A'}</span></td>
                <td class="date-display">${new Date(donation.date).toLocaleString()}</td>
                <td>${donation.phone || donation.email || 'N/A'}</td>
                <td>
                    <button onclick="editDonation(${donation.id}, '${donation.name}', ${donation.amount}, '${donation.method}', '${donation.phone}', '${donation.email}')" class="btn-edit" title="Edit">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button onclick="deleteDonation(${donation.id})" class="btn-delete" title="Delete">
                        <i class="fas fa-trash"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    }

    // Booking CRUD
    window.createBooking = async function() {
        const formData = {
            date: document.getElementById('bookingCreateDate').value,
            time: document.getElementById('bookingCreateTime').value
        };
        if (!formData.date || !formData.time) return alert('Please fill all fields');

        const result = await apiCall('/admin_main/create_booking/', {
            method: 'POST',
            body: JSON.stringify(formData)
        });

        if (result.success) {
            closeModal('bookingCreate');
            refreshTables();
            alert(result.message);
        } else {
            alert('Error: ' + result.message);
        }
    };

    window.editBooking = function(id, date, time) {
        document.getElementById('bookingEditId').value = id;
        document.getElementById('bookingEditDate').value = date;
        document.getElementById('bookingEditTime').value = time;
        openModal('bookingEdit');
    };

    window.updateBooking = async function() {
        const id = document.getElementById('bookingEditId').value;
        const formData = {
            date: document.getElementById('bookingEditDate').value,
            time: document.getElementById('bookingEditTime').value
        };

        const result = await apiCall(`/admin_main/update_booking/${id}/`, {
            method: 'POST',
            body: JSON.stringify(formData)
        });

        if (result.success) {
            closeModal('bookingEdit');
            refreshTables();
            alert(result.message);
        } else {
            alert('Error: ' + result.message);
        }
    };

    window.deleteBooking = async function(id) {
        if (!confirm('Delete this booking?')) return;

        const result = await apiCall(`/admin_main/delete_booking/${id}/`, {method: 'POST'});
        if (result.success) {
            refreshTables();
            alert(result.message);
        } else {
            alert('Error: ' + result.message);
        }
    };

    // Donation CRUD
    window.createDonation = async function() {
        const formData = {
            name: document.getElementById('donationCreateName').value,
            amount: parseFloat(document.getElementById('donationCreateAmount').value),
            method: document.getElementById('donationCreateMethod').value,
            phone: document.getElementById('donationCreatePhone').value,
            email: document.getElementById('donationCreateEmail').value
        };
        if (!formData.name || !formData.amount || !formData.method) return alert('Please fill required fields');

        const result = await apiCall('/admin_main/create_donation/', {
            method: 'POST',
            body: JSON.stringify(formData)
        });

        if (result.success) {
            closeModal('donationCreate');
            refreshTables();
            alert(result.message);
        } else {
            alert('Error: ' + result.message);
        }
    };

    window.editDonation = function(id, name, amount, method, phone, email) {
        document.getElementById('donationEditId').value = id;
        document.getElementById('donationEditName').value = name;
        document.getElementById('donationEditAmount').value = amount;
        document.getElementById('donationEditMethod').value = method;
        document.getElementById('donationEditPhone').value = phone;
        document.getElementById('donationEditEmail').value = email;
        openModal('donationEdit');
    };

    window.updateDonation = async function() {
        const id = document.getElementById('donationEditId').value;
        const formData = {
            name: document.getElementById('donationEditName').value,
            amount: parseFloat(document.getElementById('donationEditAmount').value),
            method: document.getElementById('donationEditMethod').value,
            phone: document.getElementById('donationEditPhone').value,
            email: document.getElementById('donationEditEmail').value
        };

        const result = await apiCall(`/admin_main/update_donation/${id}/`, {
            method: 'POST',
            body: JSON.stringify(formData)
        });

        if (result.success) {
            closeModal('donationEdit');
            refreshTables();
            alert(result.message);
        } else {
            alert('Error: ' + result.message);
        }
    };

    window.deleteDonation = async function(id) {
        if (!confirm('Delete this donation?')) return;

        const result = await apiCall(`/admin_main/delete_donation/${id}/`, {method: 'POST'});
        if (result.success) {
            refreshTables();
            alert(result.message);
        } else {
            alert('Error: ' + result.message);
        }
    };
});
