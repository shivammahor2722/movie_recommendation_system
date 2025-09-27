// Real-time search and filter for movies
document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("search");
    const cards = document.querySelectorAll(".card");

    searchInput.addEventListener("input", () => {
        const searchValue = searchInput.value.toLowerCase();

        cards.forEach((card) => {
            const title = card.querySelector(".card-title").innerText.toLowerCase();
            if (title.includes(searchValue)) {
                card.parentElement.style.display = "block";
            } else {
                card.parentElement.style.display = "none";
            }
        });
    });
});

    const sortSelect = document.getElementById('sortSelect');
    const movieGrid = document.getElementById('movieGrid');

    sortSelect.addEventListener('change', function () {
        const sortBy = sortSelect.value;
        const movies = Array.from(movieGrid.children);

        movies.sort((a, b) => {
            if (sortBy === 'genre') {
                return a.dataset.genre.localeCompare(b.dataset.genre);
            } else if (sortBy === 'year') {
                return b.dataset.year - a.dataset.year; // Newer movies first
            } else if (sortBy === 'rating') {
                return b.dataset.rating - a.dataset.rating; // Higher rating first
            }
        });

        movies.forEach(movie => movieGrid.appendChild(movie)); // Reattach in sorted order
    });
