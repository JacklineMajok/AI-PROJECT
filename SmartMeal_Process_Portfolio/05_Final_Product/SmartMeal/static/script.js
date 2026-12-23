// SmartMeal - Frontend functionality
console.log("SmartMeal JavaScript loaded successfully");

let allIngredients = [];
let selectedIngredients = new Set();

const mealForm = document.getElementById("meal-form");
const ingredientList = document.getElementById("ingredient-list");
const ingredientSearch = document.getElementById("ingredient-search");
const selectedCount = document.getElementById("selected-count");


// ==========================================
// 1. LOAD INGREDIENTS FROM THE DATASET
// ==========================================

async function loadIngredients() {
    try {
        const response = await fetch("/api/meals");

        if (!response.ok) {
            throw new Error("Unable to load meal data.");
        }

        const meals = await response.json();
        const ingredients = new Set();

        meals.forEach(meal => {
            meal.ingredients.split(";").forEach(ingredient => {
                const cleaned = ingredient.trim().toLowerCase();

                if (cleaned) {
                    ingredients.add(cleaned);
                }
            });
        });

        allIngredients = Array.from(ingredients).sort();

        renderIngredients();

    } catch (error) {
        ingredientList.textContent =
            "Unable to load ingredients. Please refresh the page.";

        console.error(error);
    }
}


// ==========================================
// 2. DISPLAY INGREDIENTS
// ==========================================

function renderIngredients(searchTerm = "") {

    ingredientList.innerHTML = "";

    const filteredIngredients = allIngredients.filter(
        ingredient => ingredient.includes(
            searchTerm.toLowerCase().trim()
        )
    );

    if (filteredIngredients.length === 0) {
        ingredientList.textContent = "No ingredients found.";
        return;
    }

    filteredIngredients.forEach(ingredient => {

        const button = document.createElement("button");

        button.type = "button";
        button.className = "ingredient-chip";

        const isSelected = selectedIngredients.has(ingredient);

        button.classList.toggle("selected", isSelected);
        button.setAttribute("aria-pressed", isSelected);

        button.textContent = isSelected
            ? "✓ " + ingredient
            : "+ " + ingredient;

        button.addEventListener("click", () => {

            if (selectedIngredients.has(ingredient)) {
                selectedIngredients.delete(ingredient);
            } else {
                selectedIngredients.add(ingredient);
            }

            updateSelectedCount();

            renderIngredients(ingredientSearch.value);
        });

        ingredientList.appendChild(button);
    });
}


// ==========================================
// 3. UPDATE SELECTED INGREDIENT COUNT
// ==========================================

function updateSelectedCount() {

    selectedCount.textContent =
        `${selectedIngredients.size} ingredients selected`;
}


// ==========================================
// 4. SUBMIT USER PREFERENCES
// ==========================================

async function submitPreferences(event) {

    event.preventDefault();

    const errorMessage = document.getElementById("error-message");

    const submitButton = mealForm.querySelector(
        'button[type="submit"]'
    );

    errorMessage.textContent = "";

    const budget = Number(
        document.getElementById("budget").value
    );

    if (!Number.isFinite(budget) || budget <= 0) {
        errorMessage.textContent =
            "Please enter a valid positive budget.";
        return;
    }

    const userPreferences = {
        budget: budget,
        priority: document.getElementById("priority").value,

        ingredients: Array.from(selectedIngredients),

        meal_type: document.getElementById("meal-type").value,

        food_category: document.getElementById("food-category").value,

        mode: document.querySelector(
            'input[name="mode"]:checked'
        ).value
    };

    submitButton.disabled = true;
    submitButton.textContent = "Finding your meals...";

    try {

        const response = await fetch("/api/recommend", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(userPreferences)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.error || "Unable to generate recommendations."
            );
        }

        // Save recommendations for the results page
        sessionStorage.setItem(
            "smartmealResults",
            JSON.stringify(data)
        );

        sessionStorage.setItem(
            "smartmealPreferences",
            JSON.stringify(userPreferences)
        );

        // Navigate to the separate results page
        window.location.href = "/results";

    } catch (error) {

        errorMessage.textContent = error.message;

    } finally {

        submitButton.disabled = false;
        submitButton.textContent = "✨ Find My Meals";
    }
}


// ==========================================
// 5. FORMAT DISPLAY VALUES
// ==========================================

function formatMoney(amount) {
    return `GH₵${Number(amount).toFixed(2)}`;
}

function formatPercentage(score) {
    return `${(score * 100).toFixed(1)}%`;
}

function escapeHTML(value) {

    const element = document.createElement("div");
    element.textContent = String(value);

    return element.innerHTML;
}


// ==========================================
// 6. DISPLAY RECOMMENDATIONS
// ==========================================

async function displayResults() {

    const resultsContainer = document.getElementById("meal-results");
    const resultsSummary = document.getElementById("results-summary");

    if (!resultsContainer || !resultsSummary) {
        return;
    }

    const storedResults = sessionStorage.getItem("smartmealResults");

    if (!storedResults) {

        resultsSummary.textContent =
            "No recommendations yet. Please enter your preferences.";

        return;
    }

    const data = JSON.parse(storedResults);
    const meals = data.recommendations;

    resultsContainer.innerHTML = "";

    if (meals.length === 0) {

        resultsSummary.textContent =
            "No meals match your current requirements.";

        resultsContainer.innerHTML = `
            <article class="meal-card">
                <h3>No suitable meals found</h3>
                <p>Try increasing your budget, selecting more
                ingredients or switching to Flexible mode.</p>
            </article>
        `;

        return;
    }

    resultsSummary.textContent =
        `Showing ${meals.length} of ${data.total_matches}
        suitable meals, ranked for you.`;

    let savedIds = [];
    try {
        const response = await fetch('/api/favourites');
        if (response.ok) savedIds = (await response.json()).saved_ids;
    } catch (error) { console.error(error); }
    meals.forEach((meal, index) => {

        const card = document.createElement("article");
        card.className = "meal-card";

        const finalScore = formatPercentage(meal.final_score);

        const available = meal.matched_ingredients.length
            ? meal.matched_ingredients.join(", ")
            : "None";

        const missing = meal.missing_ingredients.length
            ? meal.missing_ingredients.join(", ")
            : "None — ready to cook!";

        card.innerHTML = `

            <span class="rank-badge">
                ${index === 0 ? "★ Best match" : "Rank " + (index + 1)}
            </span>

            <h3>${escapeHTML(meal.meal_name)}</h3>

            <p class="meal-meta">
                ${escapeHTML(meal.country)} ·
                ${escapeHTML(meal.meal_type)} ·
                ${escapeHTML(meal.food_category)}
            </p>

            <div class="meal-price">
                ${formatMoney(meal.estimated_cost)}
            </div>

            <p class="saving">
                Estimated remaining budget:
                ${formatMoney(meal.remaining_budget)}
            </p>

            <div class="match-heading">
                <strong>Recommendation score</strong>
                <strong>${finalScore}</strong>
            </div>

            <div class="score-bar">
                <div class="score-fill"
                     style="width: ${finalScore}">
                </div>
            </div>

            <details class="score-details" open>
                <summary><strong>Why this meal?</strong></summary>
                <p>Within your estimated budget. You have ${meal.matched_ingredients.length} of ${meal.matched_ingredients.length + meal.missing_ingredients.length} required ingredients.</p>
                <p>Weighted contributions (percentage points): ingredient ${formatPercentage(meal.ingredient_score * (meal.weights?.ingredients ?? 0.5))}, preference ${formatPercentage(meal.preference_score * (meal.weights?.preferences ?? 0.3))}, budget ${formatPercentage(meal.budget_score * (meal.weights?.budget ?? 0.2))}. Their sum is the ranking score, not a probability.</p>

                <p>Ingredient match:
                    ${formatPercentage(meal.ingredient_score)}
                </p>

                <p>Preference match:
                    ${formatPercentage(meal.preference_score)}
                </p>

                <p>Budget score:
                    ${formatPercentage(meal.budget_score)}
                </p>

            </details>

            <div class="ingredient-details">

                <p class="available">
                    <strong>✓ Ingredients you have</strong>
                </p>

                <p>${escapeHTML(available)}</p>

                <p class="missing">
                    <strong>Ingredients you still need</strong>
                </p>

                <p>${escapeHTML(missing)}</p>

            </div>

            <p class="hint">
                Estimated whole-meal cost, not the cost
                of missing ingredients.
            </p>
        `;

        const heart = document.createElement('button');
        heart.type = 'button';
        heart.className = 'favourite-button';
        let saved = savedIds.includes(String(meal.meal_id));
        const update = () => { heart.textContent = saved ? '♥ Saved — remove' : '♡ Save meal'; heart.setAttribute('aria-pressed', String(saved)); };
        update();
        heart.onclick = async () => {
            heart.disabled = true;
            try {
                const response = await fetch('/api/favourites', {method:'POST', headers:{'Content-Type':'application/json','X-CSRF-Token':document.querySelector('meta[name="csrf-token"]').content}, body:JSON.stringify({meal_id:String(meal.meal_id),saved:!saved})});
                if (!response.ok) throw new Error('Could not update favourites');
                saved = (await response.json()).saved_ids.includes(String(meal.meal_id));
                update();
            } catch(error) { alert(error.message); } finally { heart.disabled = false; }
        };
        card.appendChild(heart);
        resultsContainer.appendChild(card);
    });
}


// ==========================================
// 7. RESTORE PREVIOUS PREFERENCES
// ==========================================

function restorePreferences() {

    const stored = sessionStorage.getItem(
        "smartmealPreferences"
    );

    if (!stored) {
        return;
    }

    const preferences = JSON.parse(stored);

    document.getElementById("budget").value =
        preferences.budget;

    document.getElementById("meal-type").value =
        preferences.meal_type;

    document.getElementById("food-category").value =
        preferences.food_category;

    document.getElementById("priority").value = preferences.priority || "balanced";
    selectedIngredients = new Set(preferences.ingredients);

    const mode = document.querySelector(
        `input[name="mode"][value="${preferences.mode}"]`
    );

    if (mode) {
        mode.checked = true;
    }

    updateSelectedCount();
}


// ==========================================
// 8. INITIALISE THE CORRECT PAGE
// ==========================================

if (mealForm) {

    restorePreferences();

    loadIngredients();

    ingredientSearch.addEventListener("input", () => {
        renderIngredients(ingredientSearch.value);
    });

    mealForm.addEventListener("submit", submitPreferences);
}

if (document.getElementById("meal-results")) {
    displayResults();
}