// Configuration
const POLL_INTERVAL = 15000; // 15 seconds
let pollTimer = null;

// DOM Elements
const eventsContainer = document.getElementById("eventsContainer");
const noEventsDiv = document.getElementById("noEvents");
const statusText = document.querySelector(".status-text");
const statusDot = document.querySelector(".dot");
const lastUpdatedSpan = document.getElementById("lastUpdated");

// Fetch events from the API
async function fetchEvents() {
  try {
    const response = await fetch("/api/events");

    if (!response.ok) {
      throw new Error("Failed to fetch events");
    }

    const events = await response.json();
    displayEvents(events);
    updateStatus(true);
    updateLastUpdated();
  } catch (error) {
    console.error("Error fetching events:", error);
    updateStatus(false);
    showError();
  }
}

// Display events in the UI
function displayEvents(events) {
  // Clear loading state
  eventsContainer.innerHTML = "";

  if (!events || events.length === 0) {
    noEventsDiv.style.display = "flex";
    return;
  }

  noEventsDiv.style.display = "none";

  events.forEach((event) => {
    const eventCard = createEventCard(event);
    eventsContainer.appendChild(eventCard);
  });
}

// Create an event card element
function createEventCard(event) {
  const card = document.createElement("div");
  card.className = `event-card ${event.action.toLowerCase()}`;

  const message = formatEventMessage(event);

  card.innerHTML = `
        <div class="event-header">
            <span class="event-type ${event.action.toLowerCase()}">${event.action}</span>
        </div>
        <div class="event-message">${message}</div>
        <div class="event-time">${event.timestamp}</div>
    `;

  return card;
}

// Format event message based on action type
function formatEventMessage(event) {
  const author = `<span class="author">${event.author}</span>`;

  switch (event.action) {
    case "PUSH":
      return `${author} pushed to <span class="branch">${event.to_branch}</span>`;

    case "PULL_REQUEST":
      return `${author} submitted a pull request from <span class="branch">${event.from_branch}</span> to <span class="branch">${event.to_branch}</span>`;

    case "MERGE":
      return `${author} merged branch <span class="branch">${event.from_branch}</span> to <span class="branch">${event.to_branch}</span>`;

    default:
      return `${author} performed ${event.action}`;
  }
}

// Update connection status
function updateStatus(connected) {
  if (connected) {
    statusText.textContent = "Connected";
    statusDot.classList.remove("disconnected");
  } else {
    statusText.textContent = "Disconnected";
    statusDot.classList.add("disconnected");
  }
}

// Update last updated timestamp
function updateLastUpdated() {
  const now = new Date();
  const timeString = now.toLocaleTimeString();
  lastUpdatedSpan.textContent = `Last updated: ${timeString}`;
}

// Show error message
function showError() {
  eventsContainer.innerHTML = `
        <div class="loading">
            <p style="color: #ef4444;">Failed to load events. Retrying...</p>
        </div>
    `;
}

// Start polling
function startPolling() {
  // Fetch immediately
  fetchEvents();

  // Then poll every 15 seconds
  pollTimer = setInterval(fetchEvents, POLL_INTERVAL);
}

// Stop polling
function stopPolling() {
  if (pollTimer) {
    clearInterval(pollTimer);
    pollTimer = null;
  }
}

// Initialize the app
function init() {
  console.log("GitHub Webhook Monitor initialized");
  console.log(`Polling every ${POLL_INTERVAL / 1000} seconds`);

  startPolling();

  // Stop polling when page is hidden (tab switched)
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      stopPolling();
    } else {
      startPolling();
    }
  });
}

// Start the application when DOM is ready
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}
