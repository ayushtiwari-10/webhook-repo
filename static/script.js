function fetchEvents() {
    fetch("/events")
        .then(response => response.json())
        .then(data => {
            const container = document.getElementById("events");
            container.innerHTML = "";

            data.forEach(event => {
                const div = document.createElement("div");
                div.className = "event-card";
                div.innerText = event.message;
                container.appendChild(div);
            });
        })
        .catch(error => {
            console.error("Error fetching events:", error);
        });
}

fetchEvents();
setInterval(fetchEvents, 15000);