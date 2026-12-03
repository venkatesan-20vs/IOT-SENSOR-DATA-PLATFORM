// FastAPI backend URL
const API_BASE_URL = "http://127.0.0.1:8000";

// Device ID
const DEVICE_ID = 1;

// Refresh interval: 5 seconds
const REFRESH_INTERVAL = 5000;

// Fetch registered device information
async function fetchDeviceInfo() {

    try {
        const response = await fetch(`${API_BASE_URL}/devices`);

        if (!response.ok) {
            throw new Error("Failed to fetch device information");
        }

        const devices = await response.json();

        const device = devices.find(
            item => item.id === DEVICE_ID
        );

        if (!device) {
            throw new Error("Device not found");
        }

        document.getElementById("device-id").textContent = device.id;

        document.getElementById("device-name").textContent =
            device.device_name;

        document.getElementById("device-location").textContent =
            device.location;

    } catch (error) {
        console.error("Device information error:", error);
    }
}

// Fetch latest sensor readings
async function fetchLatestReadings() {

    try {
        const response = await fetch(
            `${API_BASE_URL}/readings?device_id=${DEVICE_ID}`
        );

        if (!response.ok) {
            throw new Error("Failed to fetch sensor readings");
        }

        const readings = await response.json();

        if (readings.length === 0) {
            return;
        }

        // Get the latest reading
        const latestReading = readings[0];

        // Update temperature
        document.getElementById("temperature").textContent =
            `${latestReading.temperature} °C`;

        // Update humidity
        document.getElementById("humidity").textContent =
            `${latestReading.humidity} %`;

    } catch (error) {
        console.error("Sensor reading error:", error);
    }
}

let temperatureChart;
let humidityChart;
function initializeCharts() {

    const temperatureContext = document
        .getElementById("temperatureChart")
        .getContext("2d");

    const humidityContext = document
        .getElementById("humidityChart")
        .getContext("2d");

    // Temperature chart
    temperatureChart = new Chart(temperatureContext, {
        type: "line",

        data: {
            labels: [],
            datasets: [{
                label: "Temperature (°C)",
                data: [],
                borderColor: "red",
                backgroundColor: "rgba(255, 0, 0, 0.1)",
                borderWidth: 2,
                tension: 0.3
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });

    // Humidity chart
    humidityChart = new Chart(humidityContext, {
        type: "line",

        data: {
            labels: [],
            datasets: [{
                label: "Humidity (%)",
                data: [],
                borderColor: "blue",
                backgroundColor: "rgba(0, 0, 255, 0.1)",
                borderWidth: 2,
                tension: 0.3
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}

// Fetch historical readings and update charts
async function updateCharts() {

    try {
        const response = await fetch(
            `${API_BASE_URL}/readings?device_id=${DEVICE_ID}`
        );

        if (!response.ok) {
            throw new Error("Failed to fetch chart data");
        }

        const readings = await response.json();

        // Display the latest 20 readings in chronological order
        const recentReadings = readings.slice(0, 20).reverse();

        // Extract timestamps
        const labels = recentReadings.map(reading =>
            new Date(reading.recorded_at).toLocaleTimeString()
        );

        // Extract temperatures
        const temperatures = recentReadings.map(
            reading => reading.temperature
        );

        // Extract humidity values
        const humidities = recentReadings.map(
            reading => reading.humidity
        );

        // Update temperature chart
        temperatureChart.data.labels = labels;
        temperatureChart.data.datasets[0].data = temperatures;
        temperatureChart.update();

        // Update humidity chart
        humidityChart.data.labels = labels;
        humidityChart.data.datasets[0].data = humidities;
        humidityChart.update();

    } catch (error) {
        console.error("Chart update error:", error);
    }
}


// Fetch sensor statistics
async function fetchStatistics() {

    try {
        const response = await fetch(
            `${API_BASE_URL}/statistics?device_id=${DEVICE_ID}`
        );

        if (!response.ok) {
            throw new Error("Failed to fetch statistics");
        }

        const stats = await response.json();

        document.getElementById("statistics").innerHTML = `
            <h3>Temperature Statistics</h3>
            <p>Minimum: ${stats.temperature.minimum} °C</p>
            <p>Maximum: ${stats.temperature.maximum} °C</p>
            <p>Average: ${stats.temperature.average} °C</p>

            <h3>Humidity Statistics</h3>
            <p>Minimum: ${stats.humidity.minimum} %</p>
            <p>Maximum: ${stats.humidity.maximum} %</p>
            <p>Average: ${stats.humidity.average} %</p>

            <h3>Total Readings</h3>
            <p>${stats.total_readings}</p>
        `;

    } catch (error) {
        console.error("Statistics error:", error);
    }
}


// Fetch temperature alerts
async function fetchAlerts() {

    try {
        const response = await fetch(
            `${API_BASE_URL}/alerts?device_id=${DEVICE_ID}`
        );

        if (!response.ok) {
            throw new Error("Failed to fetch alerts");
        }

        const alerts = await response.json();

        const alertsContainer = document.getElementById("alerts");

        // Clear previous alerts
        alertsContainer.innerHTML = "";

        if (alerts.length === 0) {
            alertsContainer.textContent = "No alerts generated.";
            return;
        }

        // Display each alert
        alerts.forEach(alert => {

            const alertElement = document.createElement("div");

            alertElement.className = "alert-item";

            const message = document.createElement("p");
            message.textContent = alert.message;

            const timestamp = document.createElement("small");
            timestamp.textContent =
                new Date(alert.created_at).toLocaleString();

            alertElement.appendChild(message);
            alertElement.appendChild(timestamp);

            alertsContainer.appendChild(alertElement);
        });

    } catch (error) {
        console.error("Alert fetching error:", error);
    }
}

// Fetch highest temperature readings
async function fetchTopK() {

    try {
        const response = await fetch(
            `${API_BASE_URL}/readings/top-k?device_id=${DEVICE_ID}&k=5`
        );

        if (!response.ok) {
            throw new Error("Failed to fetch top readings");
        }

        const result = await response.json();

        const container = document.getElementById("top-k");

        container.innerHTML = "";

        if (result.readings.length === 0) {
            container.textContent = "No readings available.";
            return;
        }

        result.readings.forEach((reading, index) => {

            const item = document.createElement("p");

            item.textContent =
                `${index + 1}. Temperature: ${reading.temperature} °C | ` +
                `Humidity: ${reading.humidity}%`;

            container.appendChild(item);
        });

    } catch (error) {
        console.error("Top-K error:", error);
    }
}

// Main dashboard initialization
async function initializeDashboard() {

    // Create empty charts
    initializeCharts();

    // Fetch initial dashboard data
    await Promise.all([
        fetchDeviceInfo(),
        fetchLatestReadings(),
        updateCharts(),
        fetchStatistics(),
        fetchAlerts(),
        fetchTopK()
    ]);

    console.log("Dashboard initialized successfully!");
}

// Refresh dashboard data
async function refreshDashboard() {

    await Promise.all([
        fetchLatestReadings(),
        updateCharts(),
        fetchStatistics(),
        fetchAlerts(),
        fetchTopK()
    ]);
}

// Start dashboard
initializeDashboard();

// Automatically refresh every 5 seconds
setInterval(refreshDashboard, REFRESH_INTERVAL);