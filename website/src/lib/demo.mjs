// The parts of rel that the landing page shows. scripts/check-demo.mjs compares them with the real program.

export const PACKAGE = 'hello';

/** @typedef {'fix' | 'feature' | 'breaking'} Kind */
/** @typedef {{ file: string, kind: Kind, text: string }} Note */
/** @typedef {{ version: string, changelog: string, notes: Note[], terminal: string }} State */

const SECTIONS = /** @type {const} */ ([
	['breaking', 'Breaking changes'],
	['feature', 'Features'],
	['fix', 'Fixes'],
]);

/** @type {(version: string) => State} */
export const start = (version) => ({
	version,
	changelog: `# ${PACKAGE}\n\n<!-- rel ${version} -->\n## ${version}\n\n### Fixes\n\n- Keep your place in the list when you go back\n\n`,
	notes: [],
	terminal: '',
});

/** Which of the three numbers a kind of change raises: 0, 1 or 2. @type {(version: string, kind: Kind) => number} */
export const position = (version, kind) => (kind === 'fix' ? 2 : kind === 'feature' || version.startsWith('0.') ? 1 : 0);

/** @type {(state: State) => string | null} */
export function nextVersion({ version, notes }) {
	if (!notes.length) return null;
	const raised = Math.min(...notes.map((note) => position(version, note.kind)));
	return version
		.split('.')
		.map((number, i) => (i < raised ? number : i === raised ? Number(number) + 1 : 0))
		.join('.');
}

/** @type {(text: string) => string} */
function slug(text) {
	let out = '';
	let gap = false;
	for (const byte of new TextEncoder().encode(text)) {
		if (out.length >= 40) break;
		const letter = String.fromCharCode(byte).toLowerCase();
		if (byte < 128 && /[a-z0-9]/.test(letter)) {
			if (gap && out) out += '-';
			gap = false;
			out += letter;
		} else gap = true;
	}
	return out || 'change';
}

/** @type {(text: string) => string} */
function quote(text) {
	const quoted = /["$`\\!]/.test(text) ? `'${text.replaceAll("'", `'\\''`)}'` : `"${text}"`;
	return text.startsWith('-') ? `-- ${quoted}` : quoted;
}

/** What `rel` prints. @type {(state: State) => string} */
export function status(state) {
	const next = nextVersion(state);
	if (!next) return `${PACKAGE}  ${state.version}\n`;
	const items = state.notes.map((note) => `  ${note.kind.padEnd(8)}  ${note.text}\n`).join('');
	return `${PACKAGE}  ${state.version} -> ${next}\n${items}\nrelease with \`rel release\`\n`;
}

/** The changelog after the next release. @type {(state: State) => string} */
export function nextChangelog(state) {
	const next = nextVersion(state);
	if (!next) return state.changelog;
	const [title, ...older] = state.changelog.replace(/<!-- rel .* -->\n/, '').split(/(?=^## )/m);
	const sections = SECTIONS.map(([kind, heading]) => {
		const items = state.notes.filter((note) => note.kind === kind);
		return items.length ? `### ${heading}\n\n${items.map((note) => `- ${note.text}\n`).join('')}\n` : '';
	});
	return `${title}<!-- rel ${next} -->\n## ${next}\n\n${sections.join('')}${older.join('')}`;
}

/** @type {(state: State, kind: Kind, input: string) => State} */
export function add(state, kind, input) {
	const text = input.trim();
	const flag = { fix: '', feature: '-f ', breaking: '-b ' }[kind];
	const command = `$ rel add ${flag}${quote(text)}\n`;
	if (!text) return { ...state, terminal: `${command}rel: say what changed: rel add "Fix the login"\n` };
	const base = slug(`${PACKAGE} ${text}`);
	let file = `${base}.md`;
	for (let n = 2; state.notes.some((note) => note.file === file); n++) file = `${base}-${n}.md`;
	const notes = [...state.notes, { file, kind, text }].sort((a, b) => (a.file < b.file ? -1 : 1));
	const next = { ...state, notes };
	return { ...next, terminal: `${command}noted a ${kind} for ${PACKAGE} in .rel/${file}\n$ rel\n${status(next)}` };
}

/** @type {(state: State, file: string) => State} */
export function remove(state, file) {
	const next = { ...state, notes: state.notes.filter((note) => note.file !== file) };
	return { ...next, terminal: `$ git rm -qf .rel/${file}\n$ rel\n${status(next)}` };
}

/** @type {(state: State) => State} */
export function release(state) {
	const version = nextVersion(state);
	if (!version) return { ...state, terminal: '$ rel release --yes\nrel: nothing to release; add a note with `rel add`\n' };
	const tag = `${PACKAGE}@${version}`;
	const [plan, ...items] = status(state).split('\n').slice(0, -3);
	return {
		version,
		changelog: nextChangelog(state),
		notes: [],
		terminal: [
			'$ git commit -qm "Describe the changes"',
			'$ git push -q',
			'$ rel release --yes',
			`${plan}  (tag ${tag})`,
			...items,
			'  no recipes, so this only makes the tag',
			`tagged ${tag}`,
			`released ${tag}`,
			'',
		].join('\n'),
	};
}

/** The same notes on another version. @type {(state: State, version: string) => State} */
export function restart(state, version) {
	const next = { ...start(version), notes: state.notes };
	return { ...next, terminal: `$ rel\n${status(next)}` };
}
