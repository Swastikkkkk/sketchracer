import { defineConfig } from 'vite'; import react from '@vitejs/plugin-react'; import tw from '@tailwindcss/vite';
export default defineConfig({ plugins: [react(), tw()], build: { target: 'es2022', chunkSizeWarningLimit: 2000, rollupOptions: { input: { main: 'index.html' } } }, server: { port: 5199 } });
