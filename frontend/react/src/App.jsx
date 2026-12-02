
import { useState } from "react";
import "./App.css";

function App() {
  const [status] = useState("Healthy");

  return (
    <div className="app">
      <h1>Git Hooks Demo Project</h1>

      <h2>React Frontend</h2>

      <p>
        Application Status: <strong>{status}</strong>
      </p>

      <p>React test application is running successfully!</p>
    </div>
  );
}

export default App;
