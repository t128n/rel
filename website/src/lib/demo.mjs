// The demo on the landing page. The versions, the file names, the status and the changelog come from rel itself:
// tools/build-wasm.sh compiles src/web/demo.blood to rel.wasm. scripts/check-demo.mjs compares the rest with the real program.

const PACKAGE = 'hello';

/** @typedef {'fix' | 'feature' | 'breaking'} Kind */
/** @typedef {{ file: string, kind: Kind, text: string }} Note */
/** @typedef {{ version: string, changelog: string, notes: Note[], terminal: string }} State */
/** @typedef {{ next: string, status: string, changelog: string, slug: string }} Answer */

/** @type {any} */
let rel;

/** Starts rel from the bytes of rel.wasm. Call it once, before anything else here. @type {(bytes: BufferSource) => Promise<void>} */
export async function load(bytes) {
	rel = (await WebAssembly.instantiate(bytes)).instance.exports;
	rel.__wasm_call_ctors?.();
}

/** Asks rel about a state and, with `text`, for the file name of a note. @type {(state: State, text?: string) => Answer} */
function ask({ version, changelog, notes }, text = '') {
	const input = new TextEncoder().encode(JSON.stringify({ version, changelog, notes, text }));
	for (let room = 4096; ; ) {
		const at = rel.blood_alloc(input.length + room, 16) >>> 0;
		new Uint8Array(rel.memory.buffer).set(input, at);
		const length = rel.rel_demo(at, input.length, at + input.length, room) >>> 0;
		const answer = new TextDecoder().decode(new Uint8Array(rel.memory.buffer, at + input.length, Math.min(length, room)));
		rel.blood_free(at, input.length + room);
		if (length > room) {
			room = length;
			continue;
		}
		const { error, ...said } = JSON.parse(answer);
		if (error) throw new Error(error);
		return said;
	}
}

/** @type {(version: string) => State} */
export const start = (version) => ({
	version,
	changelog: `# ${PACKAGE}\n\n<!-- rel ${version} -->\n## ${version}\n\n### Fixes\n\n- Keep your place in the list when you go back\n\n`,
	notes: [],
	terminal: '',
});

/** @type {(state: State) => string | null} */
export const nextVersion = (state) => ask(state).next || null;

/** The changelog after the next release. @type {(state: State) => string} */
export const nextChangelog = (state) => ask(state).changelog;

/** @type {(text: string) => string} */
function quote(text) {
	const quoted = /["$`\\!]/.test(text) ? `'${text.replaceAll("'", `'\\''`)}'` : `"${text}"`;
	return text.startsWith('-') ? `-- ${quoted}` : quoted;
}

/** @type {(state: State, kind: Kind, input: string) => State} */
export function add(state, kind, input) {
	const text = input.trim();
	const flag = { fix: '', feature: '-f ', breaking: '-b ' }[kind];
	const command = `$ rel add ${flag}${quote(text)}\n`;
	if (!text) return { ...state, terminal: `${command}rel: say what changed: rel add "Fix the login"\n` };
	const base = ask(state, text).slug;
	let file = `${base}.md`;
	for (let n = 2; state.notes.some((note) => note.file === file); n++) file = `${base}-${n}.md`;
	const notes = [...state.notes, { file, kind, text }].sort((a, b) => (a.file < b.file ? -1 : 1));
	const next = { ...state, notes };
	return { ...next, terminal: `${command}noted a ${kind} for ${PACKAGE} in .rel/${file}\n$ rel\n${ask(next).status}` };
}

/** @type {(state: State) => State} */
export function release(state) {
	const { next: version, status, changelog } = ask(state);
	if (!version) return { ...state, terminal: '$ rel release --yes\nrel: nothing to release; add a note with `rel add`\n' };
	const tag = `${PACKAGE}@${version}`;
	const [plan, ...items] = status.split('\n').slice(0, -3);
	return {
		version,
		changelog,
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
