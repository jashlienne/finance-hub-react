import react from "@vitejs/plugin-react";
import { fileURLToPath, URL } from "node:url";
import { defineConfig, loadEnv } from "vite";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  return {
    plugins: [react()],
    resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
    // changeOrigin: false keeps the Host header, so Django's CSRF check still passes
    server: { port: 3000, proxy: { "/api": { target: env.BACKEND_URL || "http://127.0.0.1:8000", changeOrigin: false } } },
  };
});
