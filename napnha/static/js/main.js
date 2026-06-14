document.addEventListener('DOMContentLoaded', () => {
    // -----------------------------------------------------------------
    // 0. Navbar Scroll Effect
    // -----------------------------------------------------------------
    const headerNav = document.querySelector('header nav');
    
    function updateNavbar() {
        if (window.scrollY > 20) {
            headerNav.classList.add('shadow-lg', 'bg-white/95');
            headerNav.classList.remove('shadow-[0_8px_32px_0_rgba(0,0,0,0.05)]', 'bg-white/80');
        } else {
            headerNav.classList.remove('shadow-lg', 'bg-white/95');
            headerNav.classList.add('shadow-[0_8px_32px_0_rgba(0,0,0,0.05)]', 'bg-white/80');
        }
    }

    window.addEventListener('scroll', updateNavbar);
    updateNavbar(); // Initial call

    // -----------------------------------------------------------------
    // 1. Mobile Navigation Hamburger Menu Toggle
    // -----------------------------------------------------------------
    const hamburgerBtn = document.getElementById('hamburgerBtn');
    const mobileDropdown = document.getElementById('mobileDropdown');

    if (hamburgerBtn && mobileDropdown) {
        hamburgerBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            const isOpen = mobileDropdown.style.display === 'flex';
            mobileDropdown.style.display = isOpen ? 'none' : 'flex';
            hamburgerBtn.querySelector('i').className = isOpen ? 'fa-solid fa-bars' : 'fa-solid fa-xmark';
        });

        // Close dropdown when clicking outside
        document.addEventListener('click', (e) => {
            if (!mobileDropdown.contains(e.target) && !hamburgerBtn.contains(e.target)) {
                mobileDropdown.style.display = 'none';
                hamburgerBtn.querySelector('i').className = 'fa-solid fa-bars';
            }
        });
        
        // Close menu on selecting anchor links (About, Contact)
        const anchors = mobileDropdown.querySelectorAll('a[href^="#"]');
        anchors.forEach(link => {
            link.addEventListener('click', () => {
                mobileDropdown.style.display = 'none';
                hamburgerBtn.querySelector('i').className = 'fa-solid fa-bars';
            });
        });
    }

    // -----------------------------------------------------------------
    // 2. Client-side Search and Category Filters
    // -----------------------------------------------------------------
    const searchInput = document.getElementById('searchInput');
    const filterBtns = document.querySelectorAll('.filter-btn');
    const productCards = document.querySelectorAll('#productGrid .product-card');
    const noResults = document.getElementById('noResults');
    const resultsCount = document.getElementById('resultsCount');
    const clearFiltersBtn = document.getElementById('clearFiltersBtn');

    let activeFilter = 'all';
    let searchQuery = '';

    // Main Filter Function
    function applyFilters() {
        if (productCards.length === 0) return;

        let visibleCount = 0;

        productCards.forEach(card => {
            const cardCategory = card.getAttribute('data-product-category');
            const cardName = card.getAttribute('data-product-name');
            const cardDesc = card.getAttribute('data-product-desc');

            const matchesCategory = activeFilter === 'all' || cardCategory === activeFilter;
            const matchesSearch = cardName.includes(searchQuery) || cardDesc.includes(searchQuery);

            if (matchesCategory && matchesSearch) {
                card.style.display = 'flex';
                visibleCount++;
            } else {
                card.style.display = 'none';
            }
        });

        // Update count text
        if (resultsCount) {
            resultsCount.textContent = `Showing ${visibleCount} product${visibleCount !== 1 ? 's' : ''}`;
        }

        // Show "no results" block if count is 0
        if (noResults) {
            noResults.style.display = visibleCount === 0 ? 'block' : 'none';
        }
    }

    // Category Buttons Click Listeners
    if (filterBtns.length > 0) {
        filterBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                filterBtns.forEach(b => b.classList.remove('active'));
                btn.classList.add('active');

                activeFilter = btn.getAttribute('data-category').toLowerCase();
                applyFilters();
            });
        });
    }

    // Search Keyup Listener
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            searchQuery = e.target.value.toLowerCase().trim();
            applyFilters();
        });
    }

    // Clear filters helper
    if (clearFiltersBtn) {
        clearFiltersBtn.addEventListener('click', () => {
            if (searchInput) searchInput.value = '';
            searchQuery = '';
            
            filterBtns.forEach(b => b.classList.remove('active'));
            const allBtn = document.querySelector('.filter-btn[data-category="all"]');
            if (allBtn) allBtn.classList.add('active');
            activeFilter = 'all';
            
            applyFilters();
        });
    }

    // URL Query Parameter Parsing for Category redirection
    // Reads "?filter=Audio" on products page and selects the correct filter button on load.
    const urlParams = new URLSearchParams(window.location.search);
    const filterParam = urlParams.get('filter');
    if (filterParam && filterBtns.length > 0) {
        const targetBtn = Array.from(filterBtns).find(
            btn => btn.getAttribute('data-category').toLowerCase() === filterParam.toLowerCase()
        );
        if (targetBtn) {
            // Trigger click
            targetBtn.click();
        }
    }
});
