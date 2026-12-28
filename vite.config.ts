import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import path from 'path';
import {defineConfig, loadEnv, type Plugin} from 'vite';

// Estadísticas de visitas (Cloudflare Web Analytics). Solo se añaden a la web compilada y si hay token.
function cloudflareAnalytics(token: string | undefined): Plugin {
  return {
    name: 'cloudflare-analytics',
    apply: 'build',
    transformIndexHtml() {
      if (!token) return [];
      return [
        {
          tag: 'script',
          attrs: {
            type: 'module',
            src: 'https://static.cloudflareinsights.com/beacon.min.js',
            'data-cf-beacon': JSON.stringify({token}),
          },
          injectTo: 'body',
        },
      ];
    },
  };
}

export default defineConfig(({mode}) => ({
  // Rutas relativas para que funcione en GitHub Pages (https://<usuario>.github.io/<repo>/)
  base: './',
  plugins: [
    react(),
    tailwindcss(),
    cloudflareAnalytics(loadEnv(mode, process.cwd(), 'VITE_').VITE_CLOUDFLARE_ANALYTICS_TOKEN),
  ],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, '.'),
    },
  },
}));
