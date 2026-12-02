import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// The browser only ever talks to this dev server. Requests to /api are proxied to the
// backend from inside the server, so the same build works on localhost, inside Docker
// and in GitHub Codespaces (where the browser cannot reach the backend's localhost).
const apiTarget = process.env.API_PROXY_TARGET ?? "http://localhost:8000";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: true,
    port: 5173,
    // Vite rejects unknown Host headers; allow Codespaces' forwarded-port domain.
    allowedHosts: ["localhost", "127.0.0.1", ".app.github.dev"],
    proxy: {
      "/api": { target: apiTarget, changeOrigin: true },
    },
  },
});
