// Runs every command that the landing page can show with the real rel, and compares the output, version and changelog.
// Usage: node scripts/check-demo.mjs PATH_TO_REL
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { delimiter, join, resolve } from 'node:path';
import { add, nextChangelog, release, remove, start } from '../src/lib/demo.mjs';

const rel = resolve(process.argv[2] ?? 'rel');
const bin = mkdtempSync(join(tmpdir(), 'rel-demo-'));
writeFileSync(join(bin, 'rel'), `#!/bin/sh\nexec "${rel}" "$@"\n`, { mode: 0o755 });
const env = {
	...process.env,
	PATH: bin + delimiter + process.env.PATH,
	GIT_CONFIG_GLOBAL: '/dev/null',
	GIT_CONFIG_NOSYSTEM: '1',
	GIT_AUTHOR_NAME: 'rel', GIT_AUTHOR_EMAIL: 'rel@example.com',
	GIT_COMMITTER_NAME: 'rel', GIT_COMMITTER_EMAIL: 'rel@example.com',
};

let compared = 0;
for (const version of ['1.4.2', '0.4.2']) {
	const top = mkdtempSync(join(bin, 'case-'));
	const hello = join(top, 'hello');
	const git = (...args) => execFileSync('git', args, { cwd: hello, env, stdio: 'pipe' });
	execFileSync('git', ['init', '-q', '--bare', '-b', 'main', join(top, 'remote.git')], { env });
	execFileSync('git', ['init', '-q', '-b', 'main', hello], { env });
	git('remote', 'add', 'origin', '../remote.git');

	let state = start(version);
	writeFileSync(join(hello, '.rel.yml'), `name: hello\nversion: ${version}\n`);
	writeFileSync(join(hello, 'CHANGELOG.md'), state.changelog);
	git('add', '-A');
	git('commit', '-qm', 'Start');
	git('tag', `hello@${version}`);
	git('push', '-qu', 'origin', 'main', '--tags');

	const step = (next) => {
		state = next;
		const commands = state.terminal.split('\n').filter((line) => line.startsWith('$ '));
		const shown = commands
			.map((line) => `${line}\n${spawnSync('sh', ['-c', `${line.slice(2)} 2>&1`], { cwd: hello, env, encoding: 'utf8' }).stdout}`)
			.join('');
		assert.equal(state.terminal, shown);
		assert.ok(readFileSync(join(hello, '.rel.yml'), 'utf8').includes(`version: ${state.version}\n`));
		assert.equal(state.changelog, readFileSync(join(hello, 'CHANGELOG.md'), 'utf8'));
		compared++;
	};

	step(release(state));
	step(add(state, 'fix', 'Fix a crash when you sign in with an expired session'));
	step(release(state));
	step(add(state, 'fix', '  Read "quoted" names, $HOME and `code`, and don\'t stop!  '));
	step(add(state, 'feature', 'Export a report as CSV'));
	step(add(state, 'feature', 'Export a report as CSV'));
	step(add(state, 'fix', '- Größe, 한국어 and \\ too'));
	step(add(state, 'fix', '한국어'));
	step(add(state, 'fix', '   '));
	step(remove(state, 'hello-export-a-report-as-csv.md'));
	const promised = nextChangelog(state);
	step(release(state));
	assert.equal(state.changelog, promised);
	step(add(state, 'breaking', 'Remove the old export format'));
	step(add(state, 'feature', 'New layout'));
	step(release(state));
	step(add(state, 'fix', 'Fix the login'));
	step(remove(state, 'hello-fix-the-login.md'));
}
rmSync(bin, { recursive: true });
console.log(`The demo matches rel in ${compared} steps.`);
