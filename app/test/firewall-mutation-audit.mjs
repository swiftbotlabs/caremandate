// Signing-firewall self-audit: disable each `throw new Refused(...)` rule in firewall() one at a time (in a temp copy of lib/hsp.mjs),
// run the HSP tests, and require at least one test to FAIL. A rule whose removal no test notices is an unguarded rule.
// Usage: node test/firewall-mutation-audit.mjs   (exit 1 if any rule survives; writes ../FIREWALL-AUDIT.json)
import fs from 'node:fs'; import path from 'node:path'; import { spawnSync } from 'node:child_process';
const app = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const src = fs.readFileSync(path.join(app, 'lib/hsp.mjs'), 'utf8');
const start = src.indexOf('export function firewall('), end = src.indexOf('\n}\n', start);
const body = src.slice(start, end), lines = body.split('\n');
const rules = lines.map((l, i) => [l, i]).filter(([l]) => /throw new Refused\(/.test(l));
const results = []; let survived = 0;
const base = spawnSync(process.execPath, ['--test', 'test/hsp.test.mjs'], { cwd: app, encoding: 'utf8' });
if (base.status !== 0) { console.error('baseline tests fail; fix first'); process.exit(2); }
for (const [line, i] of rules) {
  const rule = (line.match(/Refused\('([^']+)'/) || [])[1] || line.trim().slice(0, 60);
  const mutated = lines.slice(); mutated[i] = line.replace(/throw new Refused\(/, 'void (');
  fs.copyFileSync(path.join(app, 'lib/hsp.mjs'), path.join(app, 'lib/hsp.mjs.audit-bak'));
  try {
    fs.writeFileSync(path.join(app, 'lib/hsp.mjs'), src.slice(0, start) + mutated.join('\n') + src.slice(end));
    const r = spawnSync(process.execPath, ['--test', 'test/hsp.test.mjs'], { cwd: app, encoding: 'utf8' });
    const failed = (r.stdout.match(/# fail (\d+)/) || [])[1];
    const caught = r.status !== 0;
    if (!caught) survived++;
    results.push({ rule, caught, failingTests: Number(failed || 0) });
    console.log(`${caught ? 'CAUGHT ' : 'SURVIVED'}  ${rule}  (${failed || 0} failing tests)`);
  } finally { fs.copyFileSync(path.join(app, 'lib/hsp.mjs.audit-bak'), path.join(app, 'lib/hsp.mjs')); fs.unlinkSync(path.join(app, 'lib/hsp.mjs.audit-bak')); }
}
fs.writeFileSync(path.join(app, '..', 'FIREWALL-AUDIT.json'), JSON.stringify({ at: new Date().toISOString(), rules: results.length, survived, results }, null, 1));
console.log(`${results.length} rules, ${results.length - survived} caught, ${survived} survived`);
process.exit(survived ? 1 : 0);
