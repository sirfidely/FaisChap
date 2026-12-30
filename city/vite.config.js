import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

/* Deux pages : index.html (FaisChap City) et rootmap.html (les modules) */
export default defineConfig({ plugins: [react()], base: './', build: { rollupOptions: { input: ['index.html', 'rootmap.html'] } } });
