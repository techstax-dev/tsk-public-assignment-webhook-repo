import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [events, setEvents] = useState([]);

  const fetchEvents = async () => {
    try {
      const res = await fetch(
        "http://localhost:5000/webhook/api/events"
      );
  
      if (!res.ok) {
        throw new Error(`HTTP error! status: ${res.status}`);
      }
  
      const data = await res.json();
      console.log("Fetched events:", data);
  
      setEvents(data);
    } catch (err) {
      console.error("Fetch failed:", err.message);
    }
  };
  
  
  

  useEffect(() => {
    fetchEvents();
    const interval = setInterval(fetchEvents, 15000);
    return () => clearInterval(interval);
  }, []);
  
  useEffect(() => {
    console.log("EVENTS STATE:", events);
  }, [events]);
  

  const formatDate = (timestamp) => {
    if (!timestamp) return "";
    return new Date(timestamp).toUTCString();
  };

  const formatMessage = (event) => {
    if (event.action === "PUSH") {
      return `${event.author} pushed to "${event.to_branch}" on ${formatDate(
        event.timestamp
      )}`;
    }

    if (event.action === "PULL_REQUEST") {
      return `${event.author} submitted a pull request from "${event.from_branch}" to "${event.to_branch}" on ${formatDate(
        event.timestamp
      )}`;
    }

    if (event.action === "MERGE") {
      return `${event.author} merged branch "${event.from_branch}" to "${event.to_branch}" on ${formatDate(
        event.timestamp
      )}`;
    }

    return "";
  };

  return (
    <div className="container">
      <h2>GitHub Activity</h2>

      {events.length === 0 ? (
        <p>No activity yet...</p>
      ) : (
        <ul>
          {events.map((event) => (
            <li key={event._id}>{formatMessage(event)}</li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default App;
