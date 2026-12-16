/**
 * ExportDisplay.js
 * Central manifest containing the file structure of generated applications.
 * This is the "Source of Truth" for your UI.
 */

export const projectStructure = {
  frontend: {
    id: "frontend",
    title: "Frontend Application",
    files: [
      { id: "f1", name: "App.js", content: "// Frontend main logic..." },
      { id: "f2", name: "index.css", content: "/* Styles */" },
      { id: "f3", name: "package.json", content: "{ 'name': 'frontend' }" }
    ]
  },
  backend: {
    id: "backend",
    title: "Backend Services",
    files: [
      { id: "b1", name: "server.js", content: "// Express server..." },
      { id: "b2", name: "routes.js", content: "// API routes..." }
    ]
  },
  config: {
    id: "config",
    title: "Configuration",
    files: [
      { id: "c1", name: ".env", content: "PORT=3000" },
      { id: "c2", name: "README.md", content: "# Project Title" }
    ]
  }
};