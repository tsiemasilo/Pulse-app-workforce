// Pulse Application JavaScript

// DOM Content Loaded Event
document.addEventListener('DOMContentLoaded', function() {
    initializeApplication();
});

// Initialize Application
function initializeApplication() {
    initializeTooltips();
    initializePopovers();
    initializeFormValidation();
    initializeDataTables();
    initializeAlerts();
    initializeDatePickers();
    initializeConfirmDialogs();
}

// Initialize Bootstrap Tooltips
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl, {
            placement: 'top',
            trigger: 'hover focus'
        });
    });
}

// Initialize Bootstrap Popovers
function initializePopovers() {
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// Form Validation
function initializeFormValidation() {
    // Bootstrap form validation
    const forms = document.querySelectorAll('.needs-validation');
    
    Array.prototype.slice.call(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            
            form.classList.add('was-validated');
        }, false);
    });
    
    // Custom validation rules
    const emailInputs = document.querySelectorAll('input[type="email"]');
    emailInputs.forEach(function(input) {
        input.addEventListener('blur', function() {
            validateEmail(this);
        });
    });
    
    const phoneInputs = document.querySelectorAll('input[type="tel"], input[name*="phone"]');
    phoneInputs.forEach(function(input) {
        input.addEventListener('blur', function() {
            validatePhone(this);
        });
    });
}

// Email Validation
function validateEmail(input) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const isValid = emailRegex.test(input.value) || input.value === '';
    
    toggleValidationClass(input, isValid);
    return isValid;
}

// Phone Validation
function validatePhone(input) {
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
    const isValid = phoneRegex.test(input.value.replace(/[\s\-\(\)]/g, '')) || input.value === '';
    
    toggleValidationClass(input, isValid);
    return isValid;
}

// Toggle Validation Class
function toggleValidationClass(input, isValid) {
    if (isValid) {
        input.classList.remove('is-invalid');
        input.classList.add('is-valid');
    } else {
        input.classList.remove('is-valid');
        input.classList.add('is-invalid');
    }
}

// Initialize Enhanced Tables
function initializeDataTables() {
    const tables = document.querySelectorAll('.table');
    
    tables.forEach(function(table) {
        // Add search functionality for large tables
        if (table.rows.length > 10) {
            addTableSearch(table);
        }
        
        // Add sorting functionality
        addTableSorting(table);
        
        // Add row selection
        addRowSelection(table);
    });
}

// Add Table Search
function addTableSearch(table) {
    const wrapper = document.createElement('div');
    wrapper.className = 'table-search-wrapper mb-3';
    
    const searchInput = document.createElement('input');
    searchInput.type = 'text';
    searchInput.className = 'form-control';
    searchInput.placeholder = 'Search table...';
    
    const searchIcon = document.createElement('div');
    searchIcon.className = 'input-group-text';
    searchIcon.innerHTML = '<i class="fas fa-search"></i>';
    
    const inputGroup = document.createElement('div');
    inputGroup.className = 'input-group';
    inputGroup.appendChild(searchInput);
    inputGroup.appendChild(searchIcon);
    
    wrapper.appendChild(inputGroup);
    table.parentNode.insertBefore(wrapper, table);
    
    searchInput.addEventListener('keyup', function() {
        filterTable(table, this.value.toLowerCase());
    });
}

// Filter Table
function filterTable(table, searchTerm) {
    const rows = table.querySelectorAll('tbody tr');
    
    rows.forEach(function(row) {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(searchTerm) ? '' : 'none';
    });
}

// Add Table Sorting
function addTableSorting(table) {
    const headers = table.querySelectorAll('thead th');
    
    headers.forEach(function(header, index) {
        if (header.textContent.trim()) {
            header.style.cursor = 'pointer';
            header.addEventListener('click', function() {
                sortTable(table, index);
            });
            
            // Add sort icon
            const sortIcon = document.createElement('i');
            sortIcon.className = 'fas fa-sort ms-1 text-muted';
            header.appendChild(sortIcon);
        }
    });
}

// Sort Table
function sortTable(table, columnIndex) {
    const rows = Array.from(table.querySelectorAll('tbody tr'));
    const isAscending = table.classList.contains('sort-asc');
    
    rows.sort(function(a, b) {
        const aText = a.cells[columnIndex].textContent.trim();
        const bText = b.cells[columnIndex].textContent.trim();
        
        // Try to parse as numbers first
        const aNum = parseFloat(aText);
        const bNum = parseFloat(bText);
        
        if (!isNaN(aNum) && !isNaN(bNum)) {
            return isAscending ? bNum - aNum : aNum - bNum;
        }
        
        // Date comparison
        const aDate = new Date(aText);
        const bDate = new Date(bText);
        
        if (!isNaN(aDate.getTime()) && !isNaN(bDate.getTime())) {
            return isAscending ? bDate - aDate : aDate - bDate;
        }
        
        // String comparison
        return isAscending ? bText.localeCompare(aText) : aText.localeCompare(bText);
    });
    
    const tbody = table.querySelector('tbody');
    rows.forEach(function(row) {
        tbody.appendChild(row);
    });
    
    // Toggle sort direction
    table.classList.toggle('sort-asc', !isAscending);
    
    // Update sort icons
    const headers = table.querySelectorAll('thead th i.fa-sort, thead th i.fa-sort-up, thead th i.fa-sort-down');
    headers.forEach(function(icon) {
        icon.className = 'fas fa-sort ms-1 text-muted';
    });
    
    const currentIcon = table.querySelectorAll('thead th')[columnIndex].querySelector('i');
    currentIcon.className = isAscending ? 'fas fa-sort-down ms-1' : 'fas fa-sort-up ms-1';
}

// Add Row Selection
function addRowSelection(table) {
    const rows = table.querySelectorAll('tbody tr');
    
    rows.forEach(function(row) {
        row.addEventListener('click', function() {
            // Remove selection from other rows
            rows.forEach(function(r) {
                r.classList.remove('table-active');
            });
            
            // Add selection to current row
            this.classList.add('table-active');
        });
    });
}

// Initialize Auto-dismissing Alerts
function initializeAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    
    alerts.forEach(function(alert) {
        // Auto-dismiss after 5 seconds
        setTimeout(function() {
            if (alert.parentNode) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000);
    });
}

// Initialize Date Pickers
function initializeDatePickers() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    
    dateInputs.forEach(function(input) {
        // Set default date format
        if (!input.value && input.hasAttribute('data-default-today')) {
            input.value = new Date().toISOString().split('T')[0];
        }
        
        // Add date validation
        input.addEventListener('change', function() {
            validateDate(this);
        });
    });
}

// Validate Date
function validateDate(input) {
    const date = new Date(input.value);
    const today = new Date();
    const isValid = date instanceof Date && !isNaN(date);
    
    // Check for future dates if required
    if (input.hasAttribute('data-no-future') && date > today) {
        toggleValidationClass(input, false);
        showValidationMessage(input, 'Future dates are not allowed');
        return false;
    }
    
    // Check for past dates if required
    if (input.hasAttribute('data-no-past') && date < today) {
        toggleValidationClass(input, false);
        showValidationMessage(input, 'Past dates are not allowed');
        return false;
    }
    
    toggleValidationClass(input, isValid);
    return isValid;
}

// Show Validation Message
function showValidationMessage(input, message) {
    let messageElement = input.parentNode.querySelector('.invalid-feedback');
    
    if (!messageElement) {
        messageElement = document.createElement('div');
        messageElement.className = 'invalid-feedback';
        input.parentNode.appendChild(messageElement);
    }
    
    messageElement.textContent = message;
}

// Initialize Confirm Dialogs
function initializeConfirmDialogs() {
    const confirmButtons = document.querySelectorAll('[data-confirm]');
    
    confirmButtons.forEach(function(button) {
        button.addEventListener('click', function(event) {
            const message = this.getAttribute('data-confirm');
            if (!confirm(message)) {
                event.preventDefault();
                return false;
            }
        });
    });
}

// Utility Functions

// Show Loading State
function showLoading(element) {
    element.classList.add('loading');
    element.disabled = true;
}

// Hide Loading State
function hideLoading(element) {
    element.classList.remove('loading');
    element.disabled = false;
}

// Show Toast Notification
function showToast(message, type = 'info') {
    const toastContainer = getOrCreateToastContainer();
    const toastId = 'toast-' + Date.now();
    
    const toastHTML = `
        <div id="${toastId}" class="toast align-items-center text-white bg-${type} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    const toast = new bootstrap.Toast(document.getElementById(toastId));
    toast.show();
    
    // Remove from DOM after hiding
    document.getElementById(toastId).addEventListener('hidden.bs.toast', function() {
        this.remove();
    });
}

// Get or Create Toast Container
function getOrCreateToastContainer() {
    let container = document.querySelector('.toast-container');
    
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        document.body.appendChild(container);
    }
    
    return container;
}

// Format Date
function formatDate(date, format = 'YYYY-MM-DD') {
    const d = new Date(date);
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    
    switch (format) {
        case 'YYYY-MM-DD':
            return `${year}-${month}-${day}`;
        case 'DD/MM/YYYY':
            return `${day}/${month}/${year}`;
        case 'MM/DD/YYYY':
            return `${month}/${day}/${year}`;
        default:
            return d.toLocaleDateString();
    }
}

// Format Currency
function formatCurrency(amount, currency = 'USD') {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currency
    }).format(amount);
}

// Debounce Function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Throttle Function
function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// API Helper Functions
const API = {
    // Generic fetch wrapper
    request: async function(url, options = {}) {
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
        };
        
        const config = { ...defaultOptions, ...options };
        
        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    },
    
    // GET request
    get: function(url) {
        return this.request(url);
    },
    
    // POST request
    post: function(url, data) {
        return this.request(url, {
            method: 'POST',
            body: JSON.stringify(data),
        });
    },
    
    // PUT request
    put: function(url, data) {
        return this.request(url, {
            method: 'PUT',
            body: JSON.stringify(data),
        });
    },
    
    // DELETE request
    delete: function(url) {
        return this.request(url, {
            method: 'DELETE',
        });
    }
};

// Export for use in other scripts
window.PulseApp = {
    showToast,
    showLoading,
    hideLoading,
    formatDate,
    formatCurrency,
    debounce,
    throttle,
    API
};
