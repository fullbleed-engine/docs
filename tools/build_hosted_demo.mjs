// Run with node --input-type=module in the starter's verified npm workspace.
// Vite compiles both entry points from source and gives their assets fresh hashes.
import { build } from 'vite';

const shared = '../browser-demo/fullbleed/';
const original = "new URL('fullbleed/', new URL(import.meta.env.BASE_URL, location.href))";
let entries = 0;
let fonts = 0;
await build({
  build: { outDir: 'hosted', assetsDir: 'assets', copyPublicDir: false },
  plugins: [{
    name: 'fullbleed-hosted-worker',
    enforce: 'pre',
    transform(source, id) {
      if (!/\/src\/(App\.tsx|DocumentEditor\.vue)$/.test(id)) return;
      if (source.split(original).length !== 2) throw new Error('Unexpected starter asset URL');
      entries++;
      return source.replace(original, "new URL('" + shared + "', new URL(import.meta.env.BASE_URL, location.href))");
    },
  }],
  experimental: {
    renderBuiltUrl(filename, { hostType, type }) {
      if (type === 'public' && hostType === 'css' && filename.startsWith('fullbleed/fonts/')) {
        fonts++;
        // Stylesheets live one directory below the app's index.html.
        return '../../browser-demo/' + filename;
      }
      return { relative: true };
    },
  },
});
if (entries !== 1 || fonts !== 1) throw new Error('Expected one worker URL and one interface font');
