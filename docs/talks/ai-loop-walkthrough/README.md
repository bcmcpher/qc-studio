# AI loop walkthrough deck

`build.js` generates the slide deck for the maintainer walkthrough of the AI loop
(issues #13, #24 and #40). The generated `.pptx` is not tracked; build it locally.

## Build the deck

1. Install Node.js 18 or later.
2. Install the dependency: `npm install` (in this folder).
3. Build the deck: `npm run build`. The output is `ai-loop-walkthrough.pptx`.

## Edit the deck

- Edit the slide content in `build.js`. Each slide is one block, with its speaker notes.
- Keep the facts in step with `docs/source/development/ai_loop.md` and the design note.
- Colors are in the `THEME` object at the top of `build.js`.
