# Contributing

`rel` is written in [Blood](https://blood-lang.org).

## Build and test

You need the Blood version that `package.blood` pins as `toolchain`, and Clang 16 or later. The end-to-end tests also need `git`, `jq`, and `node`.

```sh
blood pkg fetch
blood check
blood lint
blood test
blood build rel.main --release -o ./rel
tests/e2e/run.sh ./rel
```

The end-to-end tests replace `gh` and `npm` with small programs that only write to a file, so they never publish anything. They are a Blood package of their own, and `run.sh` passes its other arguments to `blood test`. To run one test, add a part of its name:

```sh
tests/e2e/run.sh ./rel -k "interrupted build"
```

On Windows, run these commands in Git Bash and build `./rel.exe`.

## Find your way around

| Path | Holds |
|---|---|
| `src/cli` | The commands and their arguments |
| `src/model` | Versions, notes, changelogs, and settings |
| `src/release` | The release steps |
| `recipes` | The official recipes, which other repositories use by package URL |
| `skills` | The agent skill for writing notes |
| `tools` | The scripts that the `release` workflow uses |
| `src/system` | Everything that reads files or runs programs |
| `src/web` | What the demo on the website runs as WebAssembly |
| `tests/e2e` | Tests that run the `rel` binary in real Git repositories |
| `website` | The landing page and the docs |

The code follows the [Blood style guide](https://github.com/anomalyco/blood/blob/v0.0.23/docs/guide/style.md):

- Put unit tests next to the code, as `version_tests.blood` for `version.blood`.
- Write `let x = ...` without a type, unless the compiler asks for one.
- Keep `src/model` free of files and processes, so that its tests need neither.
- After you change `deps` in a `package.blood`, run `blood pkg lock` next to it and commit `package.lock`. The builds refuse a lock file that doesn't match.
- If `rel` needs a new kind of system access, add it to `caps` in `package.blood`.

## Change the website or the docs

The docs are the Markdown files in `website/src/content/docs/docs`. You need Node 22.12 or later. The demo on the landing page runs `rel` itself as WebAssembly, so you also need Blood and `wasm-ld`, which comes with LLD:

```sh
cd website
npm ci
npm run dev
```

- Link to another page by its file, such as `[Recipes](recipes.md#rules)`. The build turns it into the right address.
- Run `npm run build` and `npm run check` before you push. The check finds broken links.
- `npm run dev` and `npm run build` first compile `src/web/demo.blood` to `website/src/lib/rel.wasm`. The demo gets its versions, file names, status, and changelogs from there.
- `website/src/lib/demo.mjs` still writes what the commands print around that. After you change those messages, compare it with `node website/scripts/check-demo.mjs ./rel`.

The brand is an editor's red pencil on a printed page:

- Red marks what an editor would do: strike out, underline, or write in the margin. Use it for nothing else, except the main button and the errata.
- Underline a fix once, a feature twice, and a breaking change three times.
- Handwriting is for versions and short remarks. Keep commands, rules, and errors in print.
- The logo is `release` with `ease` struck out. `src/assets` and `favicon.svg` hold it as outlines.

The `website` workflow publishes `main` to GitHub Pages.

## Describe your change

Add a note to every change that users notice, and commit it with the change:

```sh
./rel add "Fix the login"
./rel check origin/main
```

## Release rel

`rel` releases itself in GitHub Actions. You merge two kinds of pull requests:

1. Merge your change, with its note, into `main`. `rel ci` opens or updates a pull request called `Release rel X.Y.Z`.
2. Merge that pull request. The `release` workflow tests the commit and builds the binaries for Linux, macOS, and Windows. Then the new `rel` tags the commit and publishes them.

If the workflow fails, fix the cause and re-run the failed jobs. If you re-run them more than 7 days later, re-run all jobs, because the binaries have expired.

`rel release` on your own machine stops before the tag, because one machine can't build all binaries.

`rel` uses its own recipes by package URL, pinned in `.rel/config.yml`. A change in `recipes` takes effect here, and in other repositories, when the pinned version changes.
