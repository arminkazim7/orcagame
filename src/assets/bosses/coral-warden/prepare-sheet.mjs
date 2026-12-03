#!/usr/bin/env node
import { readFile, writeFile } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gunzipSync, gzipSync } from 'node:zlib';

const dir = dirname(fileURLToPath(import.meta.url));
const packed = resolve(dir, 'sheet.svgz');
const editable = resolve(dir, 'sheet.svg');
if (process.argv.includes('--pack')) {
  const svg = await readFile(editable);
  await writeFile(packed, gzipSync(svg, { level: 9, mtime: 0 }));
  console.log('Packed sheet.svgz');
} else {
  await writeFile(editable, gunzipSync(await readFile(packed)));
  console.log('Restored sheet.svg for editing');
}
