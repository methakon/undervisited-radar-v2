// make.fun's cap on this pack's checker (agent-fun server/proposals/pack-checker.ts packCheckerCapWrapper), written by
// the house when the pack was built: the pack's own checker is ./pack/main.ts, run here with the same three paths
// under the cap its manifest declares (compare.checker_case_sec), 2500 ms counted from this process's start. Its exit
// passes on (0 accepts, 1 rejects, anything else is its fault); past the cap it is killed and this exits 124,
// a checker fault that fails the case.
const { spawnSync } = process.getBuiltinModule('node:child_process');
const { dirname, join } = process.getBuiltinModule('node:path');
const CAP_MS = 2500;
const left = Math.max(1, Math.floor(CAP_MS - performance.now()));
const checker = join(dirname(process.argv[1]), 'pack', 'main.ts');
const r = spawnSync(process.execPath, [checker, ...process.argv.slice(2)], { stdio: ['ignore', 'ignore', 'inherit'], timeout: left, killSignal: 'SIGKILL' });
if (r.error !== undefined && r.error.code === 'ETIMEDOUT') {
  process.stderr.write('the checker ran past its ' + CAP_MS + ' ms cap\n');
  process.exit(124);
}
if (r.error !== undefined) {
  process.stderr.write('the checker did not run: ' + r.error.message + '\n');
  process.exit(2);
}
process.exit(r.status === null || r.status === 124 ? 2 : r.status);
