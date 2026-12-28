// Turns the state of the demo into HTML. The page is built with it, and the browser uses it after each action.
import { nextChangelog, nextVersion, position } from './demo.mjs';

/** @typedef {import('./demo.mjs').State} State */

const escape = (/** @type {string} */ text) => text.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);

/** @param {State} state */
function explain(state) {
	const next = nextVersion(state);
	if (!next) return `${state.version} is released and nothing is pending. Add a note to see the next version.`;
	const kinds = state.notes.map((note) => note.kind);
	const reason =
		position(state.version, 'breaking') === 1 && kinds.includes('breaking')
			? 'Before 1.0.0, a breaking change raises the middle number, like a feature does.'
			: kinds.includes('breaking')
				? 'A breaking change is the largest change here, so the first number goes up and the others start again from 0.'
				: kinds.includes('feature')
					? 'A feature is the largest change here, so the middle number goes up and the last one starts again from 0.'
					: 'There are only fixes here, so the last number goes up.';
	return `The next version is ${next}. ${reason}`;
}

/** @param {State} state */
export function view(state) {
	const next = nextVersion(state);
	const now = state.version.split('.');
	const numbers = (next ?? state.version).split('.');
	const raised = next ? Math.min(...state.notes.map((note) => position(state.version, note.kind))) : -1;
	const largest = ['breaking', 'feature', 'fix'].find((kind) => state.notes.some((note) => note.kind === kind));
	const titles = state.version.startsWith('0.')
		? ['Stays at 0 for now', 'Breaking changes and features', 'Fixes']
		: ['Breaking changes', 'Features', 'Fixes'];

	const columns = numbers
		.map((number, i) => {
			const change = i === raised ? `raised ${largest}` : i > raised && next ? 'reset' : 'same';
			const was = change === 'same' ? '' : `was ${now[i]}`;
			return `<div class="column ${change}"><div><p class="title">${titles[i]}</p><p class="number" aria-hidden="true">${number}</p><p class="was">${was}</p></div></div>`;
		})
		.join('');

	const notes = state.notes
		.map(
			(note) =>
				`<li class="note ${note.kind}" style="--column:${position(state.version, note.kind) + 1}"><p>${escape(note.text)}</p><div><span>${note.kind}</span><button type="button" data-file="${note.file}" aria-label="Delete the note: ${escape(note.text)}">Delete</button></div></li>`,
		)
		.join('');

	const text = nextChangelog(state);
	const from = next ? text.indexOf('<!-- rel') : text.length;
	const older = next ? text.indexOf('\n## ', text.indexOf(`## ${next}`)) + 1 : text.length;
	const changelog = `${escape(text.slice(0, from))}${next ? `<ins>${escape(text.slice(from, older))}</ins>` : ''}${escape(text.slice(older))}`;

	return {
		columns,
		notes,
		explain: explain(state),
		release: next ? `Release ${next}` : 'Release',
		file: next ? 'CHANGELOG.md after the release' : 'CHANGELOG.md',
		changelog,
		terminal: escape(state.terminal).replace(/^\$ .*$/gm, '<b>$&</b>'),
	};
}
