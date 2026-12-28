// Checks every internal link and anchor in dist/. Set BASE_PATH to the value that the site was built with.
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const dist = fileURLToPath(new URL('../dist/', import.meta.url));
const base = `/${process.env.BASE_PATH ?? ''}/`.replace(/\/+/g, '/');
const site = process.env.SITE || 'https://t128n.github.io';

const files = new Set(readdirSync(dist, { recursive: true }).map((file) => file.replaceAll('\\', '/')));
const pages = new Map();
for (const file of files) if (file.endsWith('.html')) pages.set(file, readFileSync(dist + file, 'utf8'));
const ids = new Map([...pages].map(([file, html]) => [file, new Set([...html.matchAll(/\sid="?([^"\s>]+)/g)].map((m) => m[1]))]));

const broken = [];
let checked = 0;
for (const [file, html] of pages) {
	const address = new URL(base + file.replace(/index\.html$/, ''), site);
	for (const [, raw] of html.replace(/<script[\s\S]*?<\/script>|<link rel="canonical"[^>]*>/g, '').matchAll(/<[^>]*?\s(?:href|src)="([^"]*)"/g)) {
		const url = new URL(raw.replaceAll('&amp;', '&'), address);
		if (url.origin !== address.origin) continue;
		checked++;
		const path = decodeURIComponent(url.pathname);
		const target = path.slice(base.length) + (path.endsWith('/') ? 'index.html' : '');
		const anchor = decodeURIComponent(url.hash.slice(1));
		if (!path.startsWith(base) || !files.has(target)) broken.push(`${file}: ${raw}`);
		else if (anchor && !ids.get(target)?.has(anchor)) broken.push(`${file}: ${raw} has no such anchor`);
	}
}

if (broken.length || !checked) {
	console.error(broken.join('\n') || 'found no links to check');
	process.exit(1);
}
console.log(`${checked} internal links on ${pages.size} pages work.`);
