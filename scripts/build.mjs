import { build, context } from 'esbuild';
import { cpSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const dist = join(root, 'dist');
const watch = process.argv.includes('--watch');

function copyStatic() {
  mkdirSync(join(dist, 'data'), { recursive: true });
  cpSync(join(root, 'index.html'), join(dist, 'index.html'));
  if (existsSync(join(root, 'public', 'data'))) {
    cpSync(join(root, 'public', 'data'), join(dist, 'data'), { recursive: true });
  }
  if (existsSync(join(root, 'public', 'site-plans'))) {
    mkdirSync(join(dist, 'site-plans'), { recursive: true });
    cpSync(join(root, 'public', 'site-plans'), join(dist, 'site-plans'), { recursive: true });
  }
}

if (!watch) {
  rmSync(dist, { recursive: true, force: true });
}
mkdirSync(dist, { recursive: true });
copyStatic();

const buildOptions = {
  entryPoints: [join(root, 'src', 'main.js'), join(root, 'src', 'styles.css')],
  bundle: true,
  outdir: dist,
  entryNames: '[name]',
  format: 'esm',
  target: ['es2022'],
  minify: !watch,
  sourcemap: watch,
  logLevel: 'info',
  loader: {
    '.svg': 'text',
  },
};

if (watch) {
  const ctx = await context(buildOptions);
  await ctx.watch();
  console.log('Watching Wixams 3D source files -> dist/');
} else {
  await build(buildOptions);
  copyStatic();
  console.log('Built Wixams 3D static bundle -> dist/');
}
