// Backend expected by the existing PowerShell wrapper; no shell interpolation.
const { spawnSync } = require('node:child_process');
const path = require('node:path');
const result = spawnSync('uv', ['run', '--locked', 'python', '.tools/check_contract_tests.py', ...process.argv.slice(2)], {
  cwd: path.resolve(__dirname, '..'), stdio: 'inherit', windowsHide: true,
});
if (result.error) { console.error(result.error.message); process.exit(1); }
process.exit(result.status === null ? 1 : result.status);
