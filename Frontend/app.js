const API_BASE = "https://https://expense-tracker-218m.onrender.com";

// =========================
// AUTHENTICATION
// =========================

function getToken() {
    return localStorage.getItem("access_token");
}


function authHeaders() {
    return {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${getToken()}`
    };
}


function logout() {
    // Remove authentication data
    localStorage.removeItem("access_token");
    localStorage.removeItem("user_email");

    // Go back to the login page
    window.location.href = "login.html";
}


// =========================
// NAVIGATION
// =========================

function showSection(sectionId) {

    document.querySelectorAll(".page-section")
        .forEach(section => {
            section.classList.remove("active-section");
        });

    document.getElementById(sectionId)
        .classList.add("active-section");


    document.querySelectorAll(".nav-item")
        .forEach(button => {
            button.classList.remove("active");
        });


    const buttons = document.querySelectorAll(".nav-item");

    buttons.forEach(button => {

        if (
            button.getAttribute("onclick") ===
            `showSection('${sectionId}')`
        ) {
            button.classList.add("active");
        }

    });


    const titles = {
        dashboard: "Dashboard",
        expenses: "Expenses",
        analytics: "Analytics",
        budget: "Budget",
        ai: "AI Insights"
    };


    document.getElementById("page-title").textContent =
        titles[sectionId] || "Expense Tracker";


    if (sectionId === "dashboard") {
        loadDashboard();
        loadAIInsights();
    }


    if (sectionId === "expenses") {
        loadExpenses();
    }


    if (sectionId === "analytics") {
        loadAnalytics();
    }


    if (sectionId === "budget") {
        loadBudget();
    }


    if (sectionId === "ai") {
        loadAIInsights();
    }
}


// =========================
// DASHBOARD
// =========================

async function loadDashboard() {

    try {

        const response = await fetch(
            `${API_BASE}/dashboard`,
            {
                headers: authHeaders()
            }
        );


        if (!response.ok) {

            throw new Error(
                `Dashboard request failed: ${response.status}`
            );

        }


        const data = await response.json();


        document.getElementById("total-expenses")
            .textContent =
            `₹${Number(data.total_expenses || 0).toFixed(2)}`;


        document.getElementById("total-transactions")
            .textContent =
            data.total_transactions || 0;


        document.getElementById("highest-expense")
            .textContent =
            `₹${Number(data.highest_expense || 0).toFixed(2)}`;


        document.getElementById("lowest-expense")
            .textContent =
            `₹${Number(data.lowest_expense || 0).toFixed(2)}`;


        displayCategoryChart(
            data.category_wise || {}
        );
        await loadMonthlyOverview();

    }

    catch (error) {

        console.error(
            "Dashboard error:",
            error
        );

    }
    
}


// =========================
// CATEGORY DISPLAY
// =========================

function displayCategoryChart(categoryData) {

    const container =
        document.getElementById("category-chart");


    container.innerHTML = "";


    const categories =
        Object.entries(categoryData);


    if (categories.length === 0) {

        container.innerHTML =
            "<p>No category data available.</p>";

        return;
    }


    const total =
        categories.reduce(
            (sum, [, amount]) =>
                sum + Number(amount),
            0
        );


    categories.forEach(
        ([category, amount]) => {

            const percentage =
                total > 0
                    ? (Number(amount) / total) * 100
                    : 0;


            const row =
                document.createElement("div");


            row.style.marginBottom = "14px";


            row.innerHTML = `
                <div style="
                    display:flex;
                    justify-content:space-between;
                    margin-bottom:5px;
                    font-size:14px;
                ">
                    <span>${category}</span>
                    <span>
                        ₹${Number(amount).toFixed(2)}
                        (${percentage.toFixed(1)}%)
                    </span>
                </div>

                <div style="
                    height:8px;
                    background:#e5e7eb;
                    border-radius:10px;
                    overflow:hidden;
                ">
                    <div style="
                        width:${percentage}%;
                        height:100%;
                        background:#4f46e5;
                    "></div>
                </div>
            `;


            container.appendChild(row);

        }
    );
}


// =========================
// EXPENSES
// =========================

async function loadExpenses() {

    const title =
        document.getElementById(
            "search-input"
        ).value.trim();


    const category =
        document.getElementById(
            "category-filter"
        ).value;


    try {

        let url =
            `${API_BASE}/expenses?` +
            `page=1&limit=100&sort=id_desc`;


        if (title) {

            url =
                `${API_BASE}/expenses/search?` +
                `title=${encodeURIComponent(title)}`;

        }

        else if (category) {

            url =
                `${API_BASE}/expenses/filter?` +
                `category=${encodeURIComponent(category)}`;

        }


        const response =
            await fetch(
                url,
                {
                    headers: authHeaders()
                }
            );


        if (!response.ok) {

            throw new Error(
                `Expenses request failed: ${response.status}`
            );

        }


        const expenses =
            await response.json();


        displayExpenses(expenses);

    }

    catch (error) {

        console.error(
            "Expenses error:",
            error
        );

        document.getElementById(
            "expenses-table"
        ).innerHTML = `
            <tr>
                <td colspan="6">
                    Unable to load expenses.
                </td>
            </tr>
        `;

    }
}


// =========================
// DISPLAY EXPENSES
// =========================

function displayExpenses(expenses) {

    const tbody =
        document.getElementById(
            "expenses-table"
        );


    tbody.innerHTML = "";


    if (
        !expenses ||
        expenses.length === 0
    ) {

        tbody.innerHTML = `
            <tr>
                <td colspan="6">
                    No expenses found.
                </td>
            </tr>
        `;

        return;
    }


    expenses.forEach(expense => {

        const row =
            document.createElement("tr");


        row.innerHTML = `
            <td>${expense.id}</td>

            <td>${escapeHTML(
                expense.title
            )}</td>

            <td>
                ₹${Number(
                    expense.amount
                ).toFixed(2)}
            </td>

            <td>
                ${escapeHTML(
                    expense.category
                )}
            </td>

            <td>
                ${expense.created_at
                    ? new Date(
                        expense.created_at
                    ).toLocaleDateString()
                    : "-"
                }
            </td>

            <td>
               <button
    class="secondary-btn"
    onclick="editExpense(${expense.id})"
>
    Edit
</button>

<button
    class="secondary-btn"
    onclick="deleteExpense(${expense.id})"
>
    Delete
</button>
            </td>
        `;


        tbody.appendChild(row);

    });
}


// =========================
// DELETE EXPENSE
// =========================

async function deleteExpense(id) {

    if (
        !confirm(
            "Are you sure you want to delete this expense?"
        )
    ) {
        return;
    }


    try {

        const response =
            await fetch(
                `${API_BASE}/expenses/${id}`,
                {
                    method: "DELETE",
                    headers: authHeaders()
                }
            );


        if (!response.ok) {

            throw new Error(
                `Delete failed: ${response.status}`
            );

        }


        await loadExpenses();
        await loadDashboard();

    }

    catch (error) {

        console.error(
            "Delete expense error:",
            error
        );

        alert(
            "Unable to delete expense."
        );

    }
}


// =========================
// ADD EXPENSE MODAL
// =========================

function openExpenseModal() {

    document
        .getElementById("expense-modal")
        .classList.add("show");
}


function closeExpenseModal() {

    document
        .getElementById("expense-modal")
        .classList.remove("show");
}


document
    .getElementById("expense-form")
    .addEventListener(
        "submit",
        async function(event) {

            event.preventDefault();


            const title =
                document.getElementById(
                    "expense-title"
                ).value.trim();


            const amount =
                Number(
                    document.getElementById(
                        "expense-amount"
                    ).value
                );


            const category =
                document.getElementById(
                    "expense-category"
                ).value;


            try {

                const response =
                    await fetch(
                        `${API_BASE}/expenses`,
                        {
                            method: "POST",

                            headers:
                                authHeaders(),

                            body:
                                JSON.stringify({
                                    title,
                                    amount,
                                    category
                                })
                        }
                    );


                if (!response.ok) {

                    const error =
                        await response.text();

                    throw new Error(error);

                }


                document
                    .getElementById(
                        "expense-form"
                    )
                    .reset();


                closeExpenseModal();


                await loadExpenses();
                await loadDashboard();

            }

            catch (error) {

                console.error(
                    "Create expense error:",
                    error
                );

                alert(
                    "Unable to create expense."
                );

            }

        }
    );


// =========================
// ANALYTICS
// =========================

async function loadAnalytics() {

    const year =
        document.getElementById(
            "analytics-year"
        ).value;


    const month =
        document.getElementById(
            "analytics-month"
        ).value;


    try {

        const response =
            await fetch(
                `${API_BASE}/analytics/monthly?` +
                `year=${year}&month=${month}`,
                {
                    headers: authHeaders()
                }
            );


        if (!response.ok) {

            throw new Error(
                `Analytics request failed: ${response.status}`
            );

        }


        const data =
            await response.json();


        document.getElementById(
            "monthly-total"
        ).textContent =
            `₹${Number(
                data.total_expenses || 0
            ).toFixed(2)}`;


        document.getElementById(
            "monthly-transactions"
        ).textContent =
            data.total_transactions || 0;


        document.getElementById(
            "monthly-average"
        ).textContent =
            `₹${Number(
                data.average_expense || 0
            ).toFixed(2)}`;


        document.getElementById(
            "monthly-highest"
        ).textContent =
            `₹${Number(
                data.highest_expense || 0
            ).toFixed(2)}`;


        displayAnalyticsCategories(
            data.category_wise || {}
        );


        await loadTopExpenses();

    }

    catch (error) {

        console.error(
            "Analytics error:",
            error
        );

    }
}


// =========================
// ANALYTICS CATEGORY
// =========================

function displayAnalyticsCategories(
    categories
) {

    const container =
        document.getElementById(
            "analytics-category"
        );


    container.innerHTML = "";


    Object.entries(categories)
        .forEach(
            ([category, amount]) => {

                const item =
                    document.createElement("div");


                item.style.display = "flex";
                item.style.justifyContent =
                    "space-between";

                item.style.padding =
                    "12px 0";

                item.style.borderBottom =
                    "1px solid #e5e7eb";


                item.innerHTML = `
                    <span>
                        ${escapeHTML(category)}
                    </span>

                    <strong>
                        ₹${Number(
                            amount
                        ).toFixed(2)}
                    </strong>
                `;


                container.appendChild(item);

            }
        );
}


// =========================
// TOP EXPENSES
// =========================

async function loadTopExpenses() {

    try {

        const response =
            await fetch(
                `${API_BASE}/analytics/top-expenses?limit=5`,
                {
                    headers: authHeaders()
                }
            );


        if (!response.ok) {

            throw new Error(
                "Top expenses request failed"
            );

        }


        const data =
            await response.json();


        const container =
            document.getElementById(
                "top-expenses"
            );


        container.innerHTML = "";


        data.forEach(
            (expense, index) => {

                const item =
                    document.createElement("div");


                item.style.display = "flex";
                item.style.justifyContent =
                    "space-between";

                item.style.padding =
                    "12px 0";

                item.style.borderBottom =
                    "1px solid #e5e7eb";


                item.innerHTML = `
                    <span>
                        ${index + 1}.
                        ${escapeHTML(
                            expense.title
                        )}
                    </span>

                    <strong>
                        ₹${Number(
                            expense.amount
                        ).toFixed(2)}
                    </strong>
                `;


                container.appendChild(item);

            }
        );

    }

    catch (error) {

        console.error(
            "Top expenses error:",
            error
        );

    }
}


// =========================
// BUDGET
// =========================

async function loadBudget() {

    try {

        const response =
            await fetch(
                `${API_BASE}/budget/`,
                {
                    headers: authHeaders()
                }
            );


        if (response.status === 404) {

            document.getElementById(
                "budget-amount"
            ).textContent = "Not Set";

            document.getElementById(
                "budget-spent"
            ).textContent = "₹0";

            document.getElementById(
                "budget-remaining"
            ).textContent = "₹0";

            document.getElementById(
                "budget-percentage"
            ).textContent = "0%";

            return;

        }


        if (!response.ok) {

            throw new Error(
                "Budget request failed"
            );

        }


        const budget =
            await response.json();


        document.getElementById(
            "budget-amount"
        ).textContent =
            `₹${Number(
                budget.monthly_budget
            ).toFixed(2)}`;


        await loadBudgetSummary();

    }

    catch (error) {

        console.error(
            "Budget error:",
            error
        );

    }
}


// =========================
// BUDGET SUMMARY
// =========================

async function loadBudgetSummary() {

    try {

        const response =
            await fetch(
                `${API_BASE}/budget/summary`,
                {
                    headers: authHeaders()
                }
            );


        if (!response.ok) {
            return;
        }


        const data =
            await response.json();


        document.getElementById(
            "budget-spent"
        ).textContent =
            `₹${Number(
                data.total_spent || 0
            ).toFixed(2)}`;


        document.getElementById(
            "budget-remaining"
        ).textContent =
            `₹${Number(
                data.remaining || 0
            ).toFixed(2)}`;


        document.getElementById(
            "budget-percentage"
        ).textContent =
            `${Number(
                data.percentage_used || 0
            ).toFixed(1)}%`;

    }

    catch (error) {

        console.error(
            "Budget summary error:",
            error
        );

    }
}


// =========================
// CREATE / UPDATE BUDGET
// =========================

async function setBudget() {

    const amount =
        Number(
            document.getElementById(
                "budget-input"
            ).value
        );


    if (!amount || amount <= 0) {

        alert(
            "Enter a valid budget amount."
        );

        return;
    }


    try {

        const existing =
            await fetch(
                `${API_BASE}/budget/`,
                {
                    headers: authHeaders()
                }
            );


        let response;


        if (existing.ok) {

            response =
                await fetch(
                    `${API_BASE}/budget/`,
                    {
                        method: "PUT",

                        headers:
                            authHeaders(),

                        body:
                            JSON.stringify({
                                monthly_budget:
                                    amount
                            })
                    }
                );

        }

        else {

            response =
                await fetch(
                    `${API_BASE}/budget/`,
                    {
                        method: "POST",

                        headers:
                            authHeaders(),

                        body:
                            JSON.stringify({
                                monthly_budget:
                                    amount
                            })
                    }
                );

        }


        if (!response.ok) {

            const error =
                await response.text();

            throw new Error(error);

        }


        document.getElementById(
            "budget-input"
        ).value = "";


        await loadBudget();

        alert(
            "Budget saved successfully."
        );

    }

    catch (error) {

        console.error(
            "Budget save error:",
            error
        );

        alert(
            "Unable to save budget."
        );

    }
}


// =========================
// AI INSIGHTS
// =========================

async function loadAIInsights() {

    // Use the current year and month
    const now = new Date();

    const year = now.getFullYear();

    const month = now.getMonth() + 1;


    try {

        const response = await fetch(
            `${API_BASE}/analytics/ai-insights?year=${year}&month=${month}`,
            {
                headers: authHeaders()
            }
        );


        if (!response.ok) {

            throw new Error(
                `AI request failed: ${response.status}`
            );

        }


        const data = await response.json();


        // Financial Summary
        document.getElementById(
            "ai-summary"
        ).textContent =
            data.summary ||
            "No summary available.";


        // Total Spent
        document.getElementById(
            "ai-total"
        ).textContent =
            `₹${Number(
                data.total_spent || 0
            ).toFixed(2)}`;


        // Highest Category
        document.getElementById(
            "ai-category"
        ).textContent =
            data.highest_category ||
            "-";


        // Category Percentage
        document.getElementById(
            "ai-percentage"
        ).textContent =
            `${Number(
                data.highest_category_percentage || 0
            ).toFixed(2)}%`;


        // Monthly Change
        document.getElementById(
            "ai-change"
        ).textContent =
            `${Number(
                data.spending_change_percentage || 0
            ).toFixed(2)}%`;


        // Insights
        displayAIList(
            "ai-insights-list",
            data.insights || []
        );


        // Recommendations
        displayAIList(
            "ai-recommendations-list",
            data.recommendations || []
        );


        // Dashboard Smart Insight
        const dashboardAI =
            document.getElementById("dashboard-ai");

        if (dashboardAI) {

            dashboardAI.textContent =
                data.insights?.[0] ||
                data.summary ||
                "No insights available.";

        }


        console.log(
            "AI insights loaded successfully:",
            data
        );

    }

    catch (error) {

        console.error(
            "AI insights error:",
            error
        );


        document.getElementById(
            "ai-summary"
        ).textContent =
            "Unable to load AI insights.";

    }
}
// =========================
// AI LIST
// =========================

function displayAIList(
    elementId,
    items
) {

    const list =
        document.getElementById(
            elementId
        );


    list.innerHTML = "";


    if (
        !items ||
        items.length === 0
    ) {

        list.innerHTML =
            "<li>No data available.</li>";

        return;
    }


    items.forEach(
        item => {

            const li =
                document.createElement("li");

            li.textContent = item;

            list.appendChild(li);

        }
    );
}


// =========================
// HTML SECURITY
// =========================

function escapeHTML(value) {

    const div =
        document.createElement("div");

    div.textContent =
        value ?? "";

    return div.innerHTML;
}


// =========================
// INITIAL LOAD
// =========================

document.addEventListener(
    "DOMContentLoaded",
    async function() {

        const token =
            getToken();


        if (!token) {

            document.getElementById(
                "user-email"
            ).textContent =
                "Not logged in";

            return;
        }


        document.getElementById(
            "user-email"
        ).textContent =
            localStorage.getItem(
                "user_email"
            ) || "User";


        await loadDashboard();

    }
);
// =========================
// MONTHLY OVERVIEW
// =========================

async function loadMonthlyOverview() {

    try {

        const year = new Date().getFullYear();

        const response = await fetch(
            `${API_BASE}/analytics/trend?year=${year}`,
            {
                headers: authHeaders()
            }
        );

        if (!response.ok) {

            throw new Error(
                `Monthly trend request failed: ${response.status}`
            );

        }

        const data = await response.json();

        const container =
            document.getElementById("monthly-overview");

        if (!container) {

            console.error(
                "monthly-overview element not found"
            );

            return;
        }

        if (!data || data.length === 0) {

            container.innerHTML =
                "<p>No monthly data available.</p>";

            return;
        }

        const maxValue = Math.max(
            ...data.map(
                item => Number(item.total || 0)
            )
        );

        container.innerHTML = `
            <div class="monthly-chart">

                ${data.map(item => {

                    const total =
                        Number(item.total || 0);

                    const height =
                        maxValue > 0
                            ? Math.max(
                                (total / maxValue) * 100,
                                total > 0 ? 5 : 0
                            )
                            : 0;

                    return `
                        <div class="month-column">

                            <div class="month-value">
                                ₹${total.toFixed(0)}
                            </div>

                            <div class="bar-area">

                                <div
                                    class="month-bar"
                                    style="height:${height}%"
                                ></div>

                            </div>

                            <div class="month-label">
                                ${item.month}
                            </div>

                        </div>
                    `;

                }).join("")}

            </div>
        `;

    }

    catch (error) {

        console.error(
            "Monthly overview error:",
            error
        );

    }
}
// ============================================
// EXPORT EXPENSES AS CSV
// ============================================

async function exportExpensesCSV() {

    try {

        const response = await fetch(
            `${API_BASE}/expenses/export`,
            {
                method: "GET",
                headers: authHeaders()
            }
        );

        if (!response.ok) {

            if (response.status === 401) {
                alert("Session expired. Please login again.");
                return;
            }

            throw new Error(
                `CSV export failed: ${response.status}`
            );
        }

        const blob = await response.blob();

        const url = window.URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = url;
        link.download = "expenses.csv";

        document.body.appendChild(link);

        link.click();

        link.remove();

        window.URL.revokeObjectURL(url);

    }

    catch (error) {

        console.error(
            "CSV export error:",
            error
        );

        alert("Unable to export expenses as CSV.");

    }
}


// ============================================
// EXPORT EXPENSES AS PDF
// ============================================

async function exportExpensesPDF() {

    try {

        const response = await fetch(
            `${API_BASE}/expenses/export/pdf`,
            {
                method: "GET",
                headers: authHeaders()
            }
        );

        if (!response.ok) {

            if (response.status === 401) {
                alert("Session expired. Please login again.");
                return;
            }

            throw new Error(
                `PDF export failed: ${response.status}`
            );
        }

        const blob = await response.blob();

        const url = window.URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = url;
        link.download = "expenses_report.pdf";

        document.body.appendChild(link);

        link.click();

        link.remove();

        window.URL.revokeObjectURL(url);

    }

    catch (error) {

        console.error(
            "PDF export error:",
            error
        );

        alert("Unable to export expenses as PDF.");

    }
}


// ============================================
// IMPORT EXPENSES FROM CSV
// ============================================

async function importExpensesCSV(input) {

    if (!input.files || input.files.length === 0) {
        return;
    }

    const file = input.files[0];

    try {

        const formData = new FormData();

        formData.append(
            "file",
            file
        );

        // authHeaders() may contain Content-Type: application/json.
        // We MUST remove it because FormData needs its own multipart boundary.

        const headers = authHeaders();

        delete headers["Content-Type"];

        const response = await fetch(
            `${API_BASE}/expenses/import`,
            {
                method: "POST",
                headers: headers,
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {

            if (response.status === 401) {
                alert("Session expired. Please login again.");
                return;
            }

            throw new Error(
                data.detail ||
                `Import failed: ${response.status}`
            );
        }

        alert(
            data.message ||
            "Expenses imported successfully."
        );

        // Refresh the expenses table
        await loadExpenses();

        // Refresh dashboard if available
        if (typeof loadDashboard === "function") {
            await loadDashboard();
        }

    }

    catch (error) {

        console.error(
            "CSV import error:",
            error
        );

        alert(
            `Unable to import expenses.\n\n${error.message}`
        );

    }

    finally {

        // Allows selecting the same file again
        input.value = "";

    }
}
async function editExpense(id) {

    const title = prompt("Enter new title:");
    if (title === null) return;

    const amount = prompt("Enter new amount:");
    if (amount === null) return;

    const category = prompt(
        "Enter category (Food, Travel, Entertainment, Subscription, Other):"
    );

    if (category === null) return;

    if (!title.trim() || !amount || !category.trim()) {
        alert("Please enter valid expense details.");
        return;
    }

    try {

        const response = await fetch(
            `${API_BASE}/expenses/${id}`,
            {
                method: "PUT",
                headers: {
                    ...authHeaders(),
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    title: title.trim(),
                    amount: Number(amount),
                    category: category.trim()
                })
            }
        );

        const data = await response.json();

        if (!response.ok) {

            if (response.status === 401) {
                alert("Session expired. Please login again.");
                return;
            }

            throw new Error(
                data.detail || `Update failed: ${response.status}`
            );
        }

        alert("Expense updated successfully.");

        await loadExpenses();

        if (typeof loadDashboard === "function") {
            await loadDashboard();
        }

    } catch (error) {

        console.error(
            "Edit expense error:",
            error
        );

        alert(
            `Unable to update expense.\n\n${error.message}`
        );
    }
}
function openAddExpenseModal() {
    const modal = document.getElementById("expense-modal");

    if (modal) {
        modal.style.display = "flex";
    }
}

function closeExpenseModal() {
    const modal = document.getElementById("expense-modal");

    if (modal) {
        modal.style.display = "none";
    }
}