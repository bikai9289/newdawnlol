import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const testsDir = path.join(root, 'tests');
const files = fs.readdirSync(testsDir)
  .filter(name => name.endsWith('.test.cjs'))
  .sort()
  .map(name => path.join('tests', name));

if (!files.length) {
  console.error('No test files found in tests/*.test.cjs');
  process.exit(1);
}

const result = spawnSync(process.execPath, ['--test', '--test-concurrency=1', ...files], {
  cwd: root,
  stdio: 'inherit'
});

process.exit(result.status ?? 1);
