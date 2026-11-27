// Build the AI-loop walkthrough deck for the maintainer meeting.
// Usage (from this folder): npm install && npm run build  ->  ai-loop-walkthrough.pptx
const pptxgen = require("pptxgenjs");

const OUT = process.argv[2] || "ai-loop-walkthrough.pptx";
const THEME = {
  name: "QC Slate",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1C252C", lt1: "FFFFFF", dk2: "26343F", lt2: "EEF2F3",
    accent1: "D9822B", accent2: "3E7C78", accent3: "8FA9B3", accent4: "B5523B",
    accent5: "6B7F8C", accent6: "C9D6DA", hlink: "3E7C78", folHlink: "6B7F8C",
  },
};
const HEX = THEME.colors;

const deck = new pptxgen();
deck.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
deck.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
deck.title = "How the AI loop works";
// Colors as hex, so the deck needs no theme post-processing.
const C = {
  text1: HEX.dk1, text2: HEX.dk2, background1: HEX.lt1, background2: HEX.lt2,
  accent1: HEX.accent1, accent2: HEX.accent2, accent3: HEX.accent3,
  accent4: HEX.accent4, accent5: HEX.accent5, accent6: HEX.accent6,
};
const W = 13.33;

deck.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.6, fontSize: 44, bold: true, color: C.background1, valign: "bottom", align: "left", fontFace: THEME.headFontFace }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.0, w: 11.7, h: 1.6, fontSize: 20, color: C.accent6, valign: "top" }, text: "" } },
  ],
});
deck.defineSlideMaster({
  title: "DARK_LIST",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 32, bold: true, color: C.background1, valign: "middle", fontFace: THEME.headFontFace }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.6, w: 12.1, h: 5.2, fontSize: 20, color: C.background1, valign: "top" }, text: "" } },
  ],
});
deck.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 32, bold: true, color: C.text2, valign: "middle", fontFace: THEME.headFontFace }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent5 },
});

function title(slide, t) { slide.addText(t, { placeholder: "title" }); }
function box(slide, x, y, w, h, fill, name) {
  slide.addShape(deck.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { type: "none" }, rectRadius: 0.08, objectName: name });
}
function text(slide, t, o) { slide.addText(t, Object.assign({ isTextBox: true, fontSize: 15, color: C.text1, valign: "top", margin: 0.08 }, o)); }
function arrow(slide, x, y, w) {
  slide.addShape(deck.shapes.RIGHT_ARROW, { x, y, w, h: 0.32, fill: { color: C.accent3 }, line: { type: "none" } });
}
function bullets(items, o = {}) {
  return items.map((s, i) => ({ text: s, options: Object.assign({ bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 6 }, o) }));
}

// 1. Title
deck.addSection({ title: "Overview" });
let s = deck.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Overview" });
s.addText("How the AI loop works", { placeholder: "title" });
s.addText([
  { text: "Evidence bundle, model feedback and evaluation in QC-Studio", options: { breakLine: true } },
  { text: "Issues #24, #40 and #13  ·  walkthrough, 2026", options: { fontSize: 16, color: C.accent3 } },
], { placeholder: "body" });
s.addNotes("Goal of the meeting: walk through what is built on the branch stack, show the serving setup, and get decisions on the open questions at the end.");

// 2. Principle
s = deck.addSlide({ masterName: "CONTENT", sectionTitle: "Overview" });
title(s, "Code computes, the model explains");
box(s, 0.6, 1.5, 5.9, 3.7, C.background2, "code card");
text(s, "Code", { x: 0.9, y: 1.7, w: 5.3, h: 0.6, fontSize: 24, bold: true, color: C.accent2, fontFace: THEME.headFontFace });
text(s, bullets([
  "Percentiles against the project and a reference",
  "Direction-aware flags and one outlier score",
  "Which views to render, by fixed rules",
  "Validation of every model reply",
]), { x: 0.9, y: 2.4, w: 5.3, h: 3.3, fontSize: 17 });
box(s, 6.85, 1.5, 5.9, 3.7, C.background2, "model card");
text(s, "Model", { x: 7.15, y: 1.7, w: 5.3, h: 0.6, fontSize: 24, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
text(s, bullets([
  "Reads the computed evidence and the views",
  "Checks that the images agree with the flags",
  "Names visible artifacts",
  "Writes structured feedback: decision, reasons, follow-up",
]), { x: 7.15, y: 2.4, w: 5.3, h: 3.3, fontSize: 17 });
text(s, "Feedback is advisory. It never sets a rating, and QC is never blocked.", { x: 0.6, y: 5.6, w: 12.1, h: 0.5, fontSize: 17, italic: true, color: C.text2 });
s.addNotes("Small models misread metric direction and arithmetic in the sandbox experiments (LLaVA 0.5B / 4B). So every number and every flag is computed in code; the model only explains and looks at the images.");

// 3. Product path
deck.addSection({ title: "Product path" });
s = deck.addSlide({ masterName: "CONTENT", sectionTitle: "Product path" });
title(s, "From pipeline outputs to feedback for the rater");
const stages = [
  ["Pipeline outputs", "MRIQC group TSV, BIDS sidecar, image and mask from qc.json", C.background2],
  ["Export", "export.py: stats, acquisition, core and targeted views", C.background2],
  ["Evidence bundle", "bundle.json, PACKAGE.md, views/*.png — one per scan", C.background2],
  ["Model adapter", "run_feedback.py with claude.py or openai_compat.py", C.background2],
  ["feedback.json", "Schema and consistency checked by feedback.py", C.background2],
];
const bw = 2.05, gap = 0.45, x0 = 0.6, y0 = 2.0;
stages.forEach(([h, d, fill], i) => {
  const x = x0 + i * (bw + gap);
  box(s, x, y0, bw, 2.6, fill, `stage ${i + 1}`);
  text(s, h, { x: x + 0.1, y: y0 + 0.15, w: bw - 0.2, h: 0.7, fontSize: 15, bold: true, color: i < 3 ? C.accent2 : C.accent1 });
  text(s, d, { x: x + 0.1, y: y0 + 0.9, w: bw - 0.2, h: 1.6, fontSize: 14 });
  if (i < stages.length - 1) arrow(s, x + bw + 0.06, y0 + 1.15, gap - 0.12);
});
text(s, "code computes", { x: 0.6, y: 4.75, w: 7.1, h: 0.4, fontSize: 14, italic: true, color: C.accent2, align: "center" });
text(s, "model explains", { x: 8.1, y: 4.75, w: 4.55, h: 0.4, fontSize: 14, italic: true, color: C.accent1, align: "center" });
box(s, 0.6, 5.5, 12.1, 1.15, C.background2, "panel note");
text(s, [
  { text: "Planned — QC review panel (add-qc-feedback-panel): ", options: { bold: true } },
  { text: "reads feedback.json only, never calls a model; raters rate the feedback itself, and the export records whether it was shown." },
], { x: 0.8, y: 5.6, w: 11.7, h: 0.95, fontSize: 15, valign: "middle" });
s.addNotes("One bundle per participant, session and QC task. Unsupported contrasts still get a bundle, with no flags; adapters skip them. A failed render gives a partial bundle without views, not an error.");

// 4. Bundle contents
s = deck.addSlide({ masterName: "CONTENT", sectionTitle: "Product path" });
title(s, "What an evidence bundle holds");
const cards = [
  ["Statistics", "Project percentile (robust z within the stratum) and reference percentile per IQM; direction-aware flags; one multivariate outlier score with its top metrics."],
  ["Acquisition", "Allowlisted sidecar fields and geometry; a protocol signature; deviations from the study's usual protocol, as their own QC check."],
  ["Views", "Three core views at fixed positions, byte-identical for the same input. Targeted views by rule: motion (bold FD), noise (SNR, background). Mask overlays when a mask exists."],
  ["Support tiers", "Supported: T1w, T2w. Fallback: FLAIR, T2starw use T2w context, project-only. Unsupported: bundle written, no flags, not sent."],
];
cards.forEach(([h, d], i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 1.5 + Math.floor(i / 2) * 2.7;
  box(s, x, y, 5.95, 2.45, C.background2, `card ${h}`);
  text(s, h, { x: x + 0.2, y: y + 0.15, w: 5.5, h: 0.5, fontSize: 20, bold: true, color: C.accent2, fontFace: THEME.headFontFace });
  text(s, d, { x: x + 0.2, y: y + 0.75, w: 5.5, h: 1.6, fontSize: 15 });
});
s.addNotes("Stats cutoffs are configurable per project (StatsConfig, recorded in the bundle). The MRIQC reference needs REFERENCE_DATA_URL, which is not set, so today bundles have project percentiles only.");

// 5. One request
s = deck.addSlide({ masterName: "CONTENT", sectionTitle: "Product path" });
title(s, "One adapter request, with its guardrails");
const flow = [
  ["Load bundle.json", "unsupported → skipped, never sent"],
  ["render_prompt()", "prompt.md + PACKAGE.md, Rater QC removed"],
  ["prompt_hash()", "over prompt text and images"],
  ["complete()", "send to the endpoint with the JSON schema"],
  ["parse_reply()", "schema validation"],
  ["check_consistency()", "flags, reasons, follow-up"],
  ["write feedback.json", "result, raw reply and errors"],
];
flow.forEach(([h, d], i) => {
  const y = 1.45 + i * 0.78;
  box(s, 6.8, y, 5.9, 0.62, i === 3 ? C.accent2 : C.background2, `flow ${i + 1}`);
  text(s, [{ text: h + "  ", options: { bold: true } }, { text: d, options: { color: i === 3 ? C.background1 : C.accent5 } }],
    { x: 6.95, y, w: 5.6, h: 0.62, fontSize: 14, valign: "middle", color: i === 3 ? C.background1 : C.text2 });
});
const guards = [
  ["Data-use flag", "Images are refused without --acknowledge_data_use, for local and cloud endpoints alike."],
  ["Rater QC stays out", "The prompt drops the Rater QC section, so the model judges the scan on its own."],
  ["Two validation levels", "Schema, then consistency: flagged metrics are flagged in the bundle and named in a reason."],
  ["Failures are kept", "Invalid replies, refusals and errors are stored with the raw reply, so they can be counted."],
];
guards.forEach(([h, d], i) => {
  const y = 1.5 + i * 1.35;
  s.addShape(deck.shapes.OVAL, { x: 0.6, y: y + 0.05, w: 0.5, h: 0.5, fill: { color: C.accent1 }, line: { type: "none" } });
  text(s, String(i + 1), { x: 0.6, y: y + 0.05, w: 0.5, h: 0.5, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0 });
  text(s, h, { x: 1.3, y, w: 4.9, h: 0.4, fontSize: 17, bold: true, color: C.text2 });
  text(s, d, { x: 1.3, y: y + 0.4, w: 4.9, h: 0.85, fontSize: 14 });
});
s.addNotes("The prompt hash covers the full rendered prompt and the images, so a template change marks old feedback stale. run_feedback keeps a result only if it is schema-valid with the same model, settings and hash.");

// 6. Evaluation path
deck.addSection({ title: "Evaluation" });
s = deck.addSlide({ masterName: "CONTENT", sectionTitle: "Evaluation" });
title(s, "Evaluation against expert labels");
const steps = ["download.py", "labels.py", "sample.py", "build.py", "run_eval.py", "report.py"];
const sw = 1.75, sg = 0.31;
steps.forEach((t, i) => {
  const x = 0.6 + i * (sw + sg);
  box(s, x, 1.45, sw, 0.75, i >= 4 ? C.accent2 : C.background2, `step ${t}`);
  text(s, t, { x, y: 1.45, w: sw, h: 0.75, fontSize: 15, bold: true, align: "center", valign: "middle", color: i >= 4 ? C.background1 : C.text2 });
  if (i < steps.length - 1) arrow(s, x + sw + 0.02, 1.66, sg - 0.04);
});
text(s, "MR-ART (OpenNeuro ds004173, CC0): 436 T1w scans, one neuroradiologist score 1/2/3 → pass / uncertain / fail.", { x: 0.6, y: 2.4, w: 12.1, h: 0.5, fontSize: 15, color: C.accent5 });
s.addTable([
  [{ text: "Variant", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
   { text: "Views sent", options: { bold: true, color: C.background1, fill: { color: C.text2 } } },
   { text: "Targeted-view reason", options: { bold: true, color: C.background1, fill: { color: C.text2 } } }],
  ["iqms", "none", "—"],
  ["core", "core views", "—"],
  ["core_targeted_stated", "core + targeted", "stated"],
  ["core_targeted_hidden", "core + targeted, shuffled", "hidden"],
], { x: 0.6, y: 3.1, w: 7.0, colW: [2.6, 2.6, 1.8], fontSize: 14, color: C.text1, border: { type: "solid", pt: 0.5, color: HEX.accent6 }, rowH: 0.45, fontFace: THEME.bodyFontFace });
box(s, 8.0, 3.1, 4.7, 3.6, C.background2, "eval rules");
text(s, bullets([
  "Blind package: no IDs, site, scanner or rater QC",
  "Control scans: clean scans with a targeted view",
  "Final replies never resent, so validity is not inflated",
  "Report: validity, agreement, Cohen's kappa",
]), { x: 8.2, y: 3.25, w: 4.3, h: 3.3, fontSize: 15 });
s.addNotes("A cell is one model and one variant. Control views cannot be exported yet (open decision). Cost: all 436 scans x 4 variants is about 1,750 requests per model.");

// 7. Deployment
deck.addSection({ title: "Deployment" });
s = deck.addSlide({ masterName: "CONTENT", sectionTitle: "Deployment" });
title(s, "Two endpoints, one adapter interface");
box(s, 0.6, 1.5, 5.0, 2.4, C.background2, "cloud card");
text(s, "Cloud: claude", { x: 0.8, y: 1.65, w: 4.6, h: 0.5, fontSize: 20, bold: true, color: C.accent2, fontFace: THEME.headFontFace });
text(s, "Anthropic API, structured JSON output. A deployment option and a benchmark.", { x: 0.8, y: 2.25, w: 4.6, h: 1.5, fontSize: 15 });
box(s, 0.6, 4.2, 5.0, 2.5, C.background2, "self-hosted card");
text(s, "Self-hosted: openai_compat", { x: 0.8, y: 4.35, w: 4.6, h: 0.5, fontSize: 20, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
text(s, "vLLM in Docker (sandbox/serving/compose.yaml). Port bound to localhost; a remote GPU host is reached by SSH tunnel.", { x: 0.8, y: 4.95, w: 4.6, h: 1.6, fontSize: 15 });
text(s, "Qwen2.5-VL-7B AWQ live check (3 bundles, RTX 5080 16 GB, vLLM 0.34.0)", { x: 6.1, y: 1.5, w: 6.6, h: 0.5, fontSize: 15, bold: true, color: C.text2 });
const stats = [["6 / 6", "schema-valid replies"], ["~290", "tokens per core view"], ["1.1–2.1 s", "per request"], ["12.5 GB", "peak GPU memory"]];
stats.forEach(([n, l], i) => {
  const x = 6.1 + (i % 2) * 3.35, y = 2.2 + Math.floor(i / 2) * 2.05;
  box(s, x, y, 3.15, 1.85, C.background2, `stat ${l}`);
  text(s, n, { x, y: y + 0.2, w: 3.15, h: 0.9, fontSize: 40, bold: true, color: C.accent1, align: "center", fontFace: THEME.headFontFace });
  text(s, l, { x, y: y + 1.1, w: 3.15, h: 0.5, fontSize: 14, color: C.accent5, align: "center" });
});
text(s, "These checks show the server works. They do not measure model quality.", { x: 6.1, y: 6.35, w: 6.6, h: 0.4, fontSize: 12, italic: true, color: C.accent5 });
s.addNotes("LLaVA-OneVision 7B fp8 also runs (5/6 valid) but uses ~6x the image tokens and gave the same pass for all three scans, including the fail. Qwen is the default local model.");

// 8. Findings so far
deck.addSection({ title: "Findings and next steps" });
s = deck.addSlide({ masterName: "CONTENT", sectionTitle: "Findings and next steps" });
title(s, "IQMs carry the signal; bundle summaries lag");
const auc = [["0.99–1.00", "AUC, best single IQM\npass vs fail"], ["0.46", "AUC, two-sided\noutlier score"], ["0.94–0.96", "AUC, label-free\nsigned IQM score"]];
auc.forEach(([n, l], i) => {
  const x = 0.6 + i * 4.1;
  box(s, x, 1.5, 3.9, 2.3, C.background2, `auc ${i}`);
  text(s, n, { x, y: 1.65, w: 3.9, h: 1.0, fontSize: 44, bold: true, color: i === 1 ? C.accent4 : C.accent2, align: "center", fontFace: THEME.headFontFace });
  text(s, l, { x, y: 2.7, w: 3.9, h: 0.9, fontSize: 15, color: C.accent5, align: "center" });
});
text(s, "MR-ART, MRIQC 0.16.1, 436 scans. About 70 % of scans are uncertain or fail, so clean scans are the outliers and flags fire on 0.3 metrics per fail scan.", { x: 0.6, y: 4.0, w: 12.1, h: 0.7, fontSize: 14, italic: true, color: C.accent5 });
const next = [["add-iqm-quality-score", "Label-free score: signed robust z per IQM, positive is worse"], ["add-community-reference", "MRIQC community IQMs as the reference, per MRIQC version"], ["add-mosaic-views", "Mosaic and larger views; first full evaluation with Qwen"]];
next.forEach(([h, d], i) => {
  const x = 0.6 + i * 4.1;
  text(s, h, { x, y: 4.95, w: 3.9, h: 0.45, fontSize: 16, bold: true, color: C.text2 });
  text(s, d, { x, y: 5.4, w: 3.9, h: 1.2, fontSize: 14 });
});
s.addNotes("Numbers from the add-iqm-quality-score proposal. The outlier score is 0.61 on 71 MRIQC 24.0.2 scans. These planned changes come before the first full evaluation.");

// 9. Status
s = deck.addSlide({ masterName: "CONTENT", sectionTitle: "Findings and next steps" });
title(s, "Where each change stands");
const hdr = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } });
const done = (t) => ({ text: t, options: { color: C.accent2, bold: true } });
const open = (t) => ({ text: t, options: { color: C.accent1, bold: true } });
s.addTable([
  [hdr("Change"), hdr("Branch"), hdr("State")],
  ["add-evidence-bundle-export", "24-evidence-bundle-export", done("Done")],
  ["add-model-feedback", "40-model-feedback", done("Done")],
  ["add-feedback-evaluation", "40-feedback-evaluation", open("Runner, report done; dataset, full run open")],
  ["add-mriqc24-bundles, add-local-model-deployment", "40-local-model-deployment", done("Done")],
  ["fix-eval-rerun-checks", "40-eval-rerun-checks", open("Planned")],
  ["quality score, community reference, mosaic views", "—", open("Planned")],
  ["add-qc-feedback-panel", "—", open("Planned")],
], { x: 0.6, y: 1.5, w: 12.1, colW: [4.6, 3.4, 4.1], fontSize: 14, color: C.text1, border: { type: "solid", pt: 0.5, color: HEX.accent6 }, rowH: 0.52, fontFace: THEME.bodyFontFace });
text(s, "Stacked branches on the fork, rebased on upstream main. No pull request open yet.", { x: 0.6, y: 6.3, w: 12.1, h: 0.4, fontSize: 14, italic: true, color: C.accent5 });
s.addNotes("Each change follows OpenSpec-style docs in plans/changes; archived specs are in plans/specs. Walkthrough page: docs/source/development/ai_loop.md.");

// 10. Decisions
s = deck.addSlide({ masterName: "DARK_LIST", sectionTitle: "Findings and next steps" });
s.addText("Decisions we need", { placeholder: "title" });
s.addText(bullets([
  "Placement: keep the code under ui/evidence_bundle/, or a top-level package as #24 sketches?",
  "Dataset: is MR-ART acceptable, or is a multi-site set with several raters available?",
  "Reference data: what is REFERENCE_DATA_URL for the MRIQC reference parquets?",
  "Control views: add an export option to render them?",
  "UI: an export button in the app, or is the CLI enough?",
], { paraSpaceAfter: 18 }), { placeholder: "body" });
s.addNotes("These are the open questions in the design note. Order by what blocks the full evaluation: dataset and reference data first.");

(async () => {
  await deck.writeFile({ fileName: OUT });
  console.log("wrote", OUT);
})();
