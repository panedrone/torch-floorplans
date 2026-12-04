import {defineConfig} from "vite";
import react from "@vitejs/plugin-react";

// npm run dev: the UI on :3001, the API of tools/serve.py behind it (FP_API, default http://127.0.0.1:8000)
const api = process.env.FP_API || "http://127.0.0.1:8000";

export default defineConfig({
    plugins: [react()],
    server: {
        port: 3001,
        proxy: {"/api": api, "/docs": api, "/openapi.json": api},
    },
});
