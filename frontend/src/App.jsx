import { BrowserRouter, Routes, Route } from "react-router-dom";

import LandingPage from "./screens/LandingPage"; // the landing page
import PromptScreen from "./screens/PromptScreen"; // the prompting  screen one
import Dashboard from "./screens/Dashboard"; // Import the dashboard screen 2 
import OutputScreen from "./screens/OutputScreen"; // this the output screen 3


export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/prompt" element={<PromptScreen />} />
        <Route path="/dashboard" element={<Dashboard />} /> 
        <Route path="/output" element={<OutputScreen />} />
       

      </Routes>
    </BrowserRouter>
  );
}