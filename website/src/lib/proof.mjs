// Sets the changelog of the demo as a page that an editor has marked up.
import { nextChangelog, nextVersion } from './demo.mjs';

/** @typedef {import('./demo.mjs').State} State */

/** One underline for a fix, two for a feature, three for a breaking change. */
const MARKS = { 'Breaking changes': 'breaking', Features: 'feature', Fixes: 'fix' };

/** @type {(text: string) => string} */
const escape = (text) => text.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);

/** @type {(state: State) => string} */
export function remark({ notes }) {
	const kinds = notes.map((note) => note.kind);
	if (kinds.includes('breaking')) return 'this breaks something, so the first number';
	if (kinds.includes('feature')) return 'a feature, so the middle number';
	return kinds.length ? 'a fix, so the last number' : '';
}

/** The pending entry is marked, the released ones aren't. @type {(state: State) => string} */
export function proof(state) {
	const pending = nextVersion(state) !== null;
	const [, ...entries] = nextChangelog(state).split(/^## /m);
	return entries
		.map((entry, n) => {
			const marked = pending && n === 0;
			let mark = '';
			const lines = entry.split('\n').map((line, row) => {
				if (row === 0) return `<h3>${escape(line)}</h3>`;
				if (line.startsWith('### ')) {
					mark = MARKS[/** @type {keyof typeof MARKS} */ (line.slice(4))];
					return `<h4>${escape(line.slice(4))}</h4>`;
				}
				return line.startsWith('- ') ? `<p><span${marked ? ` class="mark" data-kind="${mark}"` : ''}>${escape(line.slice(2))}</span></p>` : '';
			});
			const body = `<div class="entry">${lines.join('')}</div>`;
			return marked ? `<div class="insert"><b class="pen">insert</b>${body}<b class="pen">${remark(state)}</b></div>` : body;
		})
		.join('');
}
