import { mkdirSync, readdirSync } from 'node:fs';
import { resolve, relative } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = resolve(fileURLToPath(new URL('..', import.meta.url)));
const testsRoot = resolve(root, 'tests');

function collect(directory) {
  return readdirSync(directory, { withFileTypes: true }).flatMap(entry => {
    const file = resolve(directory, entry.name);
    if (entry.isDirectory()) return collect(file);
    return /\.test\.(?:js|mjs)$/.test(entry.name) ? [file] : [];
  });
}

const files = collect(testsRoot).sort();
if (files.length === 0) {
  console.error('No .test.js or .test.mjs files found under tests/.');
  process.exit(1);
}

console.log(`Running ${files.length} test files (.test.js and .test.mjs):`);
for (const file of files) console.log(`  ${relative(root, file)}`);

// Besides the human-readable spec output, write JUnit XML plus an agent-friendly
// summary (REPORT.md / report.json) to test-reports/js/ for CI and coding agents.
const reportDir = resolve(root, 'test-reports', 'js');
mkdirSync(reportDir, { recursive: true });
const junitFile = resolve(reportDir, 'junit.xml');

const result = spawnSync(process.execPath, [
  '--experimental-default-type=module',
  '--test',
  '--test-reporter=spec',
  '--test-reporter=junit',
  `--test-reporter-destination=stdout`,
  `--test-reporter-destination=${junitFile}`,
  ...files
], { cwd: root, stdio: 'inherit' });

if (result.error) throw result.error;

const summary = spawnSync(process.env.PYTHON ?? 'python3', [
  resolve(root, 'tools', 'test_report.py'), junitFile, '--title', 'Orca Adventure JavaScript test report'
], { cwd: root, stdio: 'inherit' });
if (summary.error || summary.status !== 0) {
  console.warn(`Test summary not written (JUnit XML is still at ${junitFile}).`);
}
process.exit(result.status ?? 1);
