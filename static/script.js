
document.addEventListener("DOMContentLoaded", function () {
    const dataElement = document.getElementById("chart-data");
    const chartCanvas = document.getElementById("wellnessChart");

    // Only draw a chart on the Insights page.
    if (!dataElement || !chartCanvas || typeof Chart === "undefined") {
        return;
    }

    const data = JSON.parse(dataElement.textContent);

    new Chart(chartCanvas, {
        type: "line",
        data: {
            labels: data.labels,
            datasets: [
                {
                    label: "Pain level (0–5)",
                    data: data.pain,
                    borderColor: "#d96d94",
                    backgroundColor: "rgba(217, 109, 148, 0.12)",
                    fill: true,
                    tension: 0.3
                },
                {
                    label: "Stress level (0–5)",
                    data: data.stress,
                    borderColor: "#8c78b8",
                    backgroundColor: "rgba(140, 120, 184, 0.10)",
                    fill: false,
                    tension: 0.3
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    min: 0,
                    max: 5,
                    ticks: { stepSize: 1 }
                }
            }
        }
    });
});
