import { readdirSync } from 'node:fs';
import { resolve, relative } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = resolve(fileURLToPath(new URL('..', import.meta.url)));
const scanRoots = [resolve(root, 'src'), resolve(root, 'tests'), resolve(root, 'demo')];
function collect(directory) {
  return readdirSync(directory, { withFileTypes: true }).flatMap(entry => {
    const file = resolve(directory, entry.name);
    if (entry.isDirectory()) return collect(file);
    return /\.(?:js|mjs)$/.test(entry.name) ? [file] : [];
  });
}
const files = scanRoots.flatMap(collect).sort();
let failed = 0;
for (const file of files) {
  const result = spawnSync(process.execPath, ['--experimental-default-type=module', '--check', file], { cwd: root, encoding: 'utf8' });
  if (result.status !== 0) {
    failed++;
    console.error(`Syntax check failed: ${relative(root, file)}`);
    if (result.stdout) process.stderr.write(result.stdout);
    if (result.stderr) process.stderr.write(result.stderr);
  }
}
if (failed) process.exit(1);
console.log(`Syntax check passed for ${files.length} JavaScript files across src/, tests/ and demo/.`);
