// DOM Elements
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const btnText = document.getElementById('btnText');
const loadingSpinner = document.getElementById('loadingSpinner');
const resultsSection = document.getElementById('resultsSection');
const noResults = document.getElementById('noResults');
const tableBody = document.getElementById('tableBody');
const resultsTitle = document.getElementById('resultsTitle');
const resultsCount = document.getElementById('resultsCount');

// State
let isSearching = false;

// Generate star rating
function getStarRating(rating) {
    const fullStars = Math.floor(rating);
    const hasHalfStar = rating % 1 >= 0.5;
    let stars = '⭐'.repeat(fullStars);

    if (hasHalfStar && fullStars < 5) {
        stars += '⭐';
    }

    return stars || '☆☆☆☆☆';
}

// Format price
function formatPrice(price) {
    if (!price || price === 'Not Available') {
        return '<span style="color: #9ca3af;">Not Available</span>';
    }
    return `<strong>${price}</strong>`;
}

// Truncate text
function truncateText(text, maxLength) {
    if (!text || text === 'Not Available') return text;
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}

// Create table row (matches index.html header: Name, Rating, Price, Description, Verify)
function createTableRow(product, index) {
    const row = document.createElement('tr');

    // Product Name
    const nameCell = document.createElement('td');
    nameCell.className = 'product-name';
    nameCell.textContent = truncateText(product.product_name, 50);
    nameCell.title = product.product_name;

    // Rating
    const ratingCell = document.createElement('td');
    ratingCell.className = 'rating';
    ratingCell.innerHTML = `
        <div>${getStarRating(product.rating)}</div>
        <div style="font-size: 0.85rem; color: #6b7280;">${product.rating}/5</div>
    `;

    // Price
    const priceCell = document.createElement('td');
    priceCell.className = 'price';
    priceCell.innerHTML = formatPrice(product.price);

    // Description
    const descCell = document.createElement('td');
    descCell.className = 'description';
    descCell.textContent = truncateText(product.description, 100);
    descCell.title = product.description;

    // Verify Link (uses product.product_link)
    const verifyCell = document.createElement('td');
    const verifyLink = document.createElement('a');
    verifyLink.href = product.product_link || '#';
    verifyLink.target = '_blank';
    verifyLink.rel = 'noopener noreferrer';
    verifyLink.className = 'verify-btn';
    verifyLink.textContent = '🔗 Verify';
    verifyCell.appendChild(verifyLink);

    // Append cells (5 columns)
    row.appendChild(nameCell);
    row.appendChild(ratingCell);
    row.appendChild(priceCell);
    row.appendChild(descCell);
    row.appendChild(verifyCell);

    return row;
}

// Render results
function renderResults(data) {
    // Clear previous results
    tableBody.innerHTML = '';

    if (!data.products || data.products.length === 0) {
        showNoResults();
        return;
    }

    // Update header
    resultsTitle.textContent = `Results for "${data.query}"`;
    resultsCount.textContent = `${data.total} Products`;

    // Create table rows
    data.products.forEach((product, index) => {
        const row = createTableRow(product, index);
        tableBody.appendChild(row);
    });

    // Show results section
    hideAll();
    resultsSection.classList.remove('hidden');
}

// Show loading state
function showLoading() {
    hideAll();
    loadingSpinner.classList.remove('hidden');
    searchBtn.disabled = true;
    btnText.textContent = '⏳ SEARCHING...';
}

// Show no results
function showNoResults() {
    hideAll();
    noResults.classList.remove('hidden');
}

// Hide all sections
function hideAll() {
    loadingSpinner.classList.add('hidden');
    resultsSection.classList.add('hidden');
    noResults.classList.add('hidden');
}

// Show error
function showError(message) {
    hideAll();
    noResults.classList.remove('hidden');
    noResults.innerHTML = `
        <div class="no-results-icon">❌</div>
        <h3>Error</h3>
        <p>${message}</p>
    `;
}

// Perform search
async function performSearch() {
    const query = searchInput.value.trim();

    if (!query) {
        alert('Please enter a product name');
        return;
    }

    if (isSearching) return;

    isSearching = true;
    showLoading();

    try {
        const response = await fetch('/api/search', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                query: query,
                max_reviews: 10
            })
        });

        const data = await response.json();

        if (data.success) {
            renderResults(data);
        } else {
            showError(data.error || 'Failed to fetch results');
        }

    } catch (error) {
        console.error('Search error:', error);
        showError('Network error. Please check your connection.');
    } finally {
        isSearching = false;
        searchBtn.disabled = false;
        btnText.textContent = '🔍 SEARCH';
    }
}

// Event Listeners
searchBtn.addEventListener('click', performSearch);

searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        performSearch();
    }
});

// Focus on search input on load
window.addEventListener('load', () => {
    searchInput.focus();
});
