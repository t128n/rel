import starlight from '@astrojs/starlight';
import { satteri } from '@astrojs/markdown-satteri';
import { defineConfig } from 'astro/config';

const repository = 'https://github.com/t128n/rel';

// The deploy workflow sets both. GitHub sends an empty base path for a custom domain.
const site = process.env.SITE || 'https://t128n.github.io';
const base = `/${process.env.BASE_PATH ?? ''}/`.replace(/\/+/g, '/');

// Docs link to each other as `setup.md#release`, which also works on GitHub.
const docLinks = {
	name: 'doc-links',
	link(node, context) {
		const [, page, anchor = ''] = /^([\w-]+)\.md(#.*)?$/.exec(node.url) ?? [];
		if (page) context.setProperty(node, 'url', `${base}docs/${page === 'index' ? '' : `${page}/`}${anchor}`);
	},
};

export default defineConfig({
	site,
	base,
	trailingSlash: 'always',
	compressHTML: true, // The default drops the space between a word and a tag on the next line.
	markdown: { processor: satteri({ mdastPlugins: [docLinks] }) },
	integrations: [
		starlight({
			title: 'rel',
			logo: { light: './src/assets/rel-light.svg', dark: './src/assets/rel-dark.svg', replacesTitle: true },
			favicon: '/favicon.svg',
			social: [{ icon: 'github', label: 'GitHub', href: repository }],
			editLink: { baseUrl: `${repository}/edit/main/website/` },
			customCss: ['./src/styles/fonts.css', './src/styles/docs.css'],
			expressiveCode: { styleOverrides: { borderRadius: '0', frames: { shadowColor: 'transparent' } } },
			sidebar: [
				{ label: 'Start', items: ['docs', 'docs/install', 'docs/getting-started'] },
				{
					label: 'Guides',
					items: ['docs/setup', 'docs/notes', 'docs/ci', 'docs/prereleases', 'docs/recipes', 'docs/troubleshooting'],
				},
				{ label: 'Reference', items: ['docs/reference', 'docs/how-it-works'] },
			],
		}),
	],
});
