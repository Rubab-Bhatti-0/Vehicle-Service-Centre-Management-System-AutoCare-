// Main Application JavaScript - Vehicle Service Centre Management System

// Application State
const AppState = {
    user: null,
    permissions: [],
    notifications: [],
    theme: 'light',
    
    init() {
        this.loadUser();
        this.loadTheme();
        this.loadNotifications();
        this.bindEvents();
    },
    
    loadUser() {
        const savedUser = Storage.get('user');
        if (savedUser) {
            this.user = savedUser;
            this.updateUserUI();
        } else {
            // Default admin user
            this.user = {
                name: 'Admin User',
                role: 'admin',
                email: 'admin@autocare.com',
                avatar: 'https://randomuser.me/api/portraits/men/32.jpg'
            };
        }
    },
    
    updateUserUI() {
        const userElements = document.querySelectorAll('.nav-user span');
        userElements.forEach(el => {
            el.textContent = this.user.name;
        });
        
        const avatarElements = document.querySelectorAll('.nav-user i');
        avatarElements.forEach(el => {
            el.className = 'fas fa-user-circle';
            // If we have an avatar URL, we could update it here
        });
    },
    
    loadTheme() {
        const savedTheme = Storage.get('theme', 'light');
        this.theme = savedTheme;
        document.documentElement.setAttribute('data-theme', savedTheme);
    },
    
    toggleTheme() {
        this.theme = this.theme === 'light' ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', this.theme);
        Storage.set('theme', this.theme);
    },
    
    loadNotifications() {
        // Simulate notifications from API
        this.notifications = [
            { id: 1, type: 'warning', message: '3 pending bookings need attention', time: '10 mins ago' },
            { id: 2, type: 'info', message: 'New customer registration', time: '1 hour ago' },
            { id: 3, type: 'success', message: 'Payment received for Booking #1025', time: '2 hours ago' }
        ];
    },
    
    bindEvents() {
        // Theme toggle
        const themeToggle = document.getElementById('themeToggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => this.toggleTheme());
        }
        
        // Logout button
        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => this.logout());
        }
    },
    
    logout() {
        if (confirm('Are you sure you want to logout?')) {
            Storage.remove('user');
            window.location.href = '/';
        }
    },
    
    hasPermission(permission) {
        if (this.user.role === 'admin') return true;
        return this.permissions.includes(permission);
    }
};

// Dashboard Module
const DashboardModule = {
    async loadRealTimeData() {
        try {
            const response = await fetch('/api/reports/dashboard-stats');
            const data = await response.json();
            
            // Update stats in real-time
            document.querySelectorAll('.stat-card .stat-value').forEach(card => {
                const label = card.previousElementSibling.textContent.toLowerCase();
                if (label.includes('customers')) {
                    card.textContent = data.total_customers || 0;
                } else if (label.includes('vehicles')) {
                    card.textContent = data.total_vehicles || 0;
                } else if (label.includes('bookings')) {
                    card.textContent = data.total_bookings || 0;
                } else if (label.includes('revenue')) {
                    card.textContent = Currency.format(data.total_revenue || 0);
                }
            });
        } catch (error) {
            console.error('Error loading real-time data:', error);
        }
    },
    
    async refreshAll() {
        Toast.show('Refreshing dashboard data...', 'info');
        
        try {
            await this.loadRealTimeData();
            
            // Refresh charts if they exist
            if (window.Chart && window.Chart.instances) {
                Object.values(window.Chart.instances).forEach(chart => {
                    chart.update();
                });
            }
            
            Toast.show('Dashboard refreshed successfully', 'success');
        } catch (error) {
            Toast.show('Failed to refresh dashboard', 'error');
        }
    }
};

// Search Module
const SearchModule = {
    init() {
        this.bindSearchEvents();
    },
    
    bindSearchEvents() {
        document.querySelectorAll('.search-box input').forEach(input => {
            input.addEventListener('input', debounce((e) => {
                this.performSearch(e.target.value);
            }, 300));
        });
    },
    
    async performSearch(query) {
        if (query.length < 2) return;
        
        try {
            // Determine current page and search endpoint
            const path = window.location.pathname;
            let endpoint = '';
            
            if (path.includes('customers')) {
                endpoint = '/api/customers/search';
            } else if (path.includes('vehicles')) {
                endpoint = '/api/vehicles/search';
            } else if (path.includes('bookings')) {
                // Search will be handled by the page's own search function
                return;
            }
            
            if (endpoint) {
                const response = await fetch(`${endpoint}?q=${encodeURIComponent(query)}`);
                const results = await response.json();
                this.displaySearchResults(results);
            }
        } catch (error) {
            console.error('Search error:', error);
        }
    },
    
    displaySearchResults(results) {
        // This would be implemented per page
        console.log('Search results:', results);
    }
};

// Print Module
const PrintModule = {
    init() {
        this.bindPrintEvents();
    },
    
    bindPrintEvents() {
        document.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === 'p') {
                e.preventDefault();
                this.printCurrentPage();
            }
        });
    },
    
    printCurrentPage() {
        const printContent = this.getPrintableContent();
        const printWindow = window.open('', '_blank');
        
        printWindow.document.write(`
            <!DOCTYPE html>
            <html>
            <head>
                <title>Print - ${document.title}</title>
                <style>
                    body { font-family: Arial, sans-serif; padding: 20px; }
                    .print-header { text-align: center; margin-bottom: 30px; }
                    .print-footer { text-align: center; margin-top: 30px; color: #666; }
                    table { width: 100%; border-collapse: collapse; margin: 20px 0; }
                    th, td { padding: 10px; border: 1px solid #ddd; }
                    th { background: #f5f5f5; }
                    .no-print { display: none; }
                </style>
            </head>
            <body>
                ${printContent}
                <div class="print-footer">
                    <p>Printed from AutoCare Service Centre - ${new Date().toLocaleString()}</p>
                </div>
                <script>
                    window.onload = function() { window.print(); }
                <\/script>
            </body>
            </html>
        `);
        printWindow.document.close();
    },
    
    getPrintableContent() {
        const content = document.querySelector('.container') || document.body;
        const clone = content.cloneNode(true);
        
        // Remove elements that shouldn't be printed
        clone.querySelectorAll('.no-print, .navbar, .filter-bar, .page-header button, .action-buttons').forEach(el => {
            el.remove();
        });
        
        return clone.innerHTML;
    }
};

// Notification Module
const NotificationModule = {
    notifications: [],
    
    async loadNotifications() {
        try {
            // Simulate API call
            this.notifications = [
                { id: 1, type: 'warning', title: 'Pending Bookings', message: '3 bookings are pending', time: '10 mins ago', read: false },
                { id: 2, type: 'info', title: 'New Customer', message: 'Ali Khan registered', time: '1 hour ago', read: true },
                { id: 3, type: 'success', title: 'Payment Received', message: 'Booking #1025 paid $150', time: '2 hours ago', read: true }
            ];
            
            this.updateBadge();
        } catch (error) {
            console.error('Error loading notifications:', error);
        }
    },
    
    updateBadge() {
        const unreadCount = this.notifications.filter(n => !n.read).length;
        const badge = document.querySelector('.notification-badge');
        
        if (badge) {
            badge.textContent = unreadCount;
            badge.style.display = unreadCount > 0 ? 'flex' : 'none';
        }
    },
    
    markAsRead(id) {
        const notification = this.notifications.find(n => n.id === id);
        if (notification) {
            notification.read = true;
            this.updateBadge();
        }
    },
    
    markAllAsRead() {
        this.notifications.forEach(n => n.read = true);
        this.updateBadge();
    }
};

// Main Application Initialization
class AutoCareApp {
    constructor() {
        this.modules = {
            appState: AppState,
            dashboard: DashboardModule,
            search: SearchModule,
            print: PrintModule,
            notifications: NotificationModule
        };
    }
    
    async init() {
        console.log('🚀 AutoCare Service Centre - Initializing...');
        
        try {
            // Initialize all modules
            Object.values(this.modules).forEach(module => {
                if (typeof module.init === 'function') {
                    module.init();
                }
            });
            
            // Check for unsaved changes
            this.bindUnsavedChangesWarning();
            
            // Initialize service worker for PWA
            this.initServiceWorker();
            
            // Set up auto-refresh for dashboard
            if (window.location.pathname === '/dashboard') {
                this.setupAutoRefresh();
            }
            
            console.log('✅ Application initialized successfully');
            
        } catch (error) {
            console.error('❌ Application initialization failed:', error);
            Toast.show('Application failed to initialize', 'error');
        }
    }
    
    bindUnsavedChangesWarning() {
        let formChanged = false;
        
        document.querySelectorAll('form').forEach(form => {
            const inputs = form.querySelectorAll('input, select, textarea');
            inputs.forEach(input => {
                input.addEventListener('change', () => {
                    formChanged = true;
                });
            });
            
            form.addEventListener('submit', () => {
                formChanged = false;
            });
        });
        
        window.addEventListener('beforeunload', (e) => {
            if (formChanged) {
                e.preventDefault();
                e.returnValue = 'You have unsaved changes. Are you sure you want to leave?';
            }
        });
    }
    
    initServiceWorker() {
        if ('serviceWorker' in navigator) {
            window.addEventListener('load', () => {
                navigator.serviceWorker.register('/sw.js').catch(error => {
                    console.log('Service Worker registration failed:', error);
                });
            });
        }
    }
    
    setupAutoRefresh() {
        // Refresh dashboard data every 30 seconds
        setInterval(() => {
            if (document.visibilityState === 'visible') {
                this.modules.dashboard.loadRealTimeData();
            }
        }, 30000);
        
        // Refresh when tab becomes visible
        document.addEventListener('visibilitychange', () => {
            if (document.visibilityState === 'visible') {
                this.modules.dashboard.loadRealTimeData();
            }
        });
    }
    
    // Utility methods
    static formatDate(date) {
        return new Date(date).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    }
    
    static formatCurrency(amount) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD'
        }).format(amount);
    }
    
    static async confirmAction(message) {
        return new Promise((resolve) => {
            if (confirm(message)) {
                resolve(true);
            } else {
                resolve(false);
            }
        });
    }
    
    static showLoading(message = 'Loading...') {
        const loadingEl = document.createElement('div');
        loadingEl.className = 'global-loading';
        loadingEl.innerHTML = `
            <div class="loading-overlay">
                <div class="loading-spinner"></div>
                <div class="loading-text">${message}</div>
            </div>
        `;
        
        loadingEl.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 9999;
        `;
        
        const overlayStyle = document.createElement('style');
        overlayStyle.textContent = `
            .loading-spinner {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                width: 40px;
                height: 40px;
                animation: spin 1s linear infinite;
                margin-bottom: 15px;
            }
            .loading-text {
                color: white;
                font-size: 16px;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        `;
        
        document.head.appendChild(overlayStyle);
        document.body.appendChild(loadingEl);
        
        return loadingEl;
    }
    
    static hideLoading(loadingEl) {
        if (loadingEl && loadingEl.parentNode) {
            loadingEl.parentNode.removeChild(loadingEl);
        }
    }
}

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    const app = new AutoCareApp();
    window.AutoCareApp = app;
    app.init();
});

// Global error handler
window.addEventListener('error', (event) => {
    console.error('Global error caught:', event.error);
    
    // Don't show error toast for network errors (they're handled separately)
    if (event.error && !event.error.message.includes('Failed to fetch')) {
        Toast.show('An unexpected error occurred. Please refresh the page.', 'error');
    }
    
    return false;
});

// Network status monitoring
window.addEventListener('online', () => {
    Toast.show('Back online. Syncing data...', 'success');
    
    // Sync any pending operations
    if (window.AutoCareApp && window.AutoCareApp.modules) {
        window.AutoCareApp.modules.dashboard.loadRealTimeData();
    }
});

window.addEventListener('offline', () => {
    Toast.show('You are offline. Some features may not work.', 'warning');
});