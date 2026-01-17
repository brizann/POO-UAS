// Live search
const searchInput = document.getElementById("search-input");
const productCards = document.querySelectorAll(".product-card");
searchInput.addEventListener("input", () => {
    const val = searchInput.value.toLowerCase();
    productCards.forEach(card => {
        card.style.display = card.dataset.title.includes(val) ? "block" : "none";
    });
});

// Filter category
const categorySelect = document.getElementById("category-select");
categorySelect.addEventListener("change", () => {
    const val = categorySelect.value;
    const params = new URLSearchParams(window.location.search);
    if(val) params.set('category', val); else params.delete('category');
    window.location.search = params.toString();
});
