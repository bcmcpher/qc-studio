"""Tests for the evaluation runner (``sandbox/evaluation/run_eval.py``), with a fake adapter."""

import csv
import json
import shutil
import struct
import sys
import zlib
from pathlib import Path
from typing import Any

import pytest

from evidence_bundle.feedback import load_feedback
from evidence_bundle.models import (
    AcquisitionDeviation,
    AcquisitionMetadata,
    DistributionContext,
    EvidenceBundle,
    MetricEvidence,
    ProvenanceMetadata,
    RaterQC,
    ScannerMetadata,
    SequenceMetadata,
    ViewRef,
)

SANDBOX_DIR = Path(__file__).resolve().parents[2] / "sandbox"
if str(SANDBOX_DIR) not in sys.path:
    sys.path.insert(0, str(SANDBOX_DIR))

from model_adapters import claude, openai_compat  # noqa: E402
from model_adapters.base import ModelAdapter  # noqa: E402
from evaluation import run_eval  # noqa: E402
from evaluation import report  # noqa: E402
from evaluation.run_eval import VARIANTS  # noqa: E402

VARIANT = {v.name: v for v in VARIANTS}
SETTINGS = {"images": True}
"""The settings ``FakeAdapter`` records."""


def _png(width: int, height: int) -> bytes:
    """A valid grey PNG of the given size."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    raw = b"".join(b"\0" + b"\x80" * width for _ in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def _view(name, kind: Any = "core", plane: Any = "axial", rule=None, control=False):
    return ViewRef(
        path=f"views/{name}.png",
        kind=kind,
        plane=plane,
        slice_positions=[0.0],
        placement="mni",
        window_percentiles=(1.0, 99.0),
        rule=rule,
        control=control,
    )


def _metric(name, flags=()):
    return MetricEvidence(
        name=name,
        value=0.5,
        display_name=name.upper(),
        category="noise_and_tissue_contrast",
        direction_of_concern="higher_worse",
        evidence_strength="medium",
        project_percentile=50.0,
        reference_percentile=50.0,
        flags=list(flags),
        context_category="project" if flags else "normal",
    )


def _write_bundle(bundle_dir: Path, bundle: EvidenceBundle) -> None:
    (bundle_dir / "views").mkdir(parents=True)
    for view in bundle.views:
        (bundle_dir / view.path).write_bytes(_png(75, 40))
    (bundle_dir / "bundle.json").write_text(bundle.model_dump_json(), encoding="utf-8")
    (bundle_dir / "PACKAGE.md").write_text("# exported package\n", encoding="utf-8")


def _bundle(pid: str, flagged: bool) -> EvidenceBundle:
    core = [_view("core_axial"), _view("core_sagittal", plane="sagittal")]
    noise = _view("targeted_noise", kind="targeted", rule="noise", control=not flagged)
    return EvidenceBundle(
        participant_id=pid,
        session_id="ses-01",
        pipeline="mriqc",
        qc_task="anat",
        bids_name=f"{pid}_ses-01_T1w",
        suffix="T1w",
        support="supported",
        context_suffix="T1w",
        acquisition=AcquisitionMetadata(
            site="SiteAlpha",
            scanner=ScannerMetadata(Manufacturer="Siemens", ManufacturersModelName="Prisma", SoftwareVersions="syngo_E11"),
            sequence=SequenceMetadata(RepetitionTime=2.3),
            provenance=ProvenanceMetadata(mriqc_version="24.0.0", md5sum="d41d8cd98f00b204"),
        ),
        acquisition_deviations=[
            AcquisitionDeviation(field="Manufacturer", value="Siemens", expected="GE", share=0.9, n=40),
            AcquisitionDeviation(field="FlipAngle", value=8.0, expected=9.0, share=0.9, n=40),
        ],
        project=DistributionContext(n=40, filters={"site": "SiteAlpha"}),
        reference=DistributionContext(n=1200, filters={"Manufacturer": "Siemens", "MagneticFieldStrength": "3", "VoxelSize": "1x1x1"}),
        metrics=[_metric("snr_wm", flags=["project_outlier"] if flagged else []), _metric("cjv")],
        views=[*core, noise],
        rater_qc=RaterQC(rater_id="rater1", final_qc="FAIL", notes="ghosting"),
    )


@pytest.fixture
def bundle_root(tmp_path):
    """Two exported bundles: sub-01 has a flagged SNR and a targeted noise view; sub-02 is clean
    and has the noise view as a control."""
    root = tmp_path / "bundles"
    _write_bundle(root / "sub-01" / "anat", _bundle("sub-01", flagged=True))
    _write_bundle(root / "sub-02" / "anat", _bundle("sub-02", flagged=False))
    return root


class FakeAdapter(ModelAdapter):
    """Flags ``snr_wm`` and fails every scan, so the clean control scan is a false confirmation."""

    name = "fake"

    def __init__(self, **kwargs):
        kwargs.setdefault("acknowledge_data_use", True)
        super().__init__("fake-1", **kwargs)
        self.calls: list[tuple[str, list[Path]]] = []

    def complete(self, prompt, images):
        self.calls.append((prompt, list(images)))
        return json.dumps(
            dict(
                decision="fail",
                confidence="medium",
                summary="Low WM SNR.",
                reasons=["snr_wm is low."],
                flagged_metrics=["snr_wm"],
                recommended_followup=["Inspect the background view."],
            )
        )


def _run(bundle_root, out_dir, adapter, variants=VARIANTS, overwrite=False):
    key = run_eval.model_key(adapter.name, adapter.model_id)
    jobs, unreadable = run_eval.plan(bundle_root, out_dir, key, variants, adapter.settings, overwrite=overwrite)
    assert not unreadable
    return run_eval.run(jobs, adapter), key


def _rows(path: Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


class TestVariants:
    def test_view_sets(self):
        bundle = _bundle("sub-01", flagged=True)
        assert run_eval.variant_bundle(bundle, VARIANT["iqms"]).views == []
        assert [v.kind for v in run_eval.variant_bundle(bundle, VARIANT["core"]).views] == ["core", "core"]
        assert len(run_eval.variant_bundle(bundle, VARIANT["core_targeted_stated"]).views) == 3

    def test_stated_reason_names_rule(self):
        text = run_eval.views_text(_bundle("sub-01", flagged=True).views, "stated")
        assert "![targeted axial, rule noise](views/targeted_noise.png)" in text
        assert "![core sagittal](views/core_sagittal.png)" in text

    def test_hidden_reason_drops_rule_and_kind(self):
        text = run_eval.views_text(_bundle("sub-01", flagged=True).views, "hidden")
        assert "noise" not in text.replace("targeted_noise.png", "")
        assert "targeted" not in text.replace("targeted_noise.png", "")
        assert "core" not in text.replace("core_axial.png", "").replace("core_sagittal.png", "")
        assert "![axial view](views/targeted_noise.png)" in text

    def test_staged_views_get_neutral_names(self):
        staged = run_eval.variant_bundle(_bundle("sub-01", flagged=True), VARIANT["core_targeted_hidden"])
        assert [v.path for v in staged.views] == ["views/view_01.png", "views/view_02.png", "views/view_03.png"]
        assert "noise" in {v.rule for v in staged.views}  # kept in bundle.json for the evaluation, never in the prompt

    def test_hidden_views_shuffled_stably(self):
        orders = set()
        for pid in ("sub-01", "sub-03", "sub-04", "sub-05", "sub-06", "sub-07"):
            bundle = _bundle(pid, flagged=True)
            hidden = [v.rule for v in run_eval.variant_bundle(bundle, VARIANT["core_targeted_hidden"]).views]
            assert hidden == [v.rule for v in run_eval.variant_bundle(bundle, VARIANT["core_targeted_hidden"]).views]
            orders.add(tuple(hidden))
            stated = [v.rule for v in run_eval.variant_bundle(bundle, VARIANT["core_targeted_stated"]).views]
            assert stated == [None, None, "noise"]
        assert len(orders) > 1  # the targeted view is not always last

    @pytest.mark.parametrize("reason", ["stated", "hidden"])
    def test_control_never_named(self, reason):
        text = run_eval.package_text(_bundle("sub-02", flagged=False), reason)
        assert "control" not in text.lower()

    def test_package_keeps_evidence(self):
        text = run_eval.package_text(_bundle("sub-01", flagged=True), "stated")
        assert "`snr_wm`" in text and "Flagged metrics: `snr_wm`" in text
        assert "| sequence | `RepetitionTime` | 2.3 |" in text and "`mriqc_version`" in text
        assert "`FlipAngle`: 8" in text
        assert "- Project: used" in text and "- MRIQC reference: used" in text

    @pytest.mark.parametrize("reason", ["stated", "hidden"])
    def test_package_withholds_identifiers_and_rater(self, reason):
        text = run_eval.package_text(_bundle("sub-01", flagged=True), reason)
        for leak in (
            "sub-01",
            "ses-01",
            "mriqc /",
            "anat",
            "SiteAlpha",
            "site",
            "Siemens",
            "Prisma",
            "syngo",
            "Manufacturer",
            "MagneticFieldStrength",
            "VoxelSize",
            "n=40",
            "1200",
            "d41d8cd98f00b204",
            "md5sum",
            "Rater QC",
            "rater1",
            "ghosting",
            "FAIL",
        ):
            assert leak not in text, leak

    def test_model_key_is_filesystem_safe(self):
        key = run_eval.model_key("openai_compat", "org/llava 7b:q4")
        assert key.startswith("openai_compat__org-llava-7b-q4-") and "/" not in key
        assert run_eval.model_key("fake", None).startswith("fake__default-")

    def test_model_key_keeps_similar_ids_apart(self):
        assert run_eval.model_key("openai_compat", "org/model:v1") != run_eval.model_key("openai_compat", "org-model-v1")

    def test_model_key_separates_endpoints_and_settings(self):
        base = run_eval.model_key("openai_compat", "llava", "http://a:8000/v1")
        assert base != run_eval.model_key("openai_compat", "llava", "http://b:8000/v1")
        assert base != run_eval.model_key("openai_compat", "llava", "http://a:8000/v1", {"max_tokens": 512})
        assert "a:8000" not in base

    def test_no_images_keeps_only_iqms(self):
        assert [v.name for v in run_eval.variants_for(None, images=False)] == ["iqms"]
        assert [v.name for v in run_eval.variants_for(["core"], images=True)] == ["core"]


class TestRun:
    def test_one_cell_folder_per_bundle_and_variant(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        adapter = FakeAdapter()
        counts, key = _run(bundle_root, out, adapter)
        assert counts == {"ok": 8}
        for variant in VARIANTS:
            cell = out / key / variant.name / "sub-01" / "anat"
            assert load_feedback(cell).status == "ok"
            assert json.loads((cell / "cell.json").read_text())["variant"] == variant.name
        # The exported bundle is left untouched.
        assert not (bundle_root / "sub-01" / "anat" / "feedback.json").exists()

    def test_images_follow_variant(self, bundle_root, tmp_path):
        adapter = FakeAdapter()
        _run(bundle_root, tmp_path / "out", adapter, variants=[VARIANT["iqms"], VARIANT["core"], VARIANT["core_targeted_hidden"]])
        sent = sorted(len(images) for _, images in adapter.calls)
        assert sent == [0, 0, 2, 2, 3, 3]
        assert all("No images are attached" in prompt for prompt, images in adapter.calls if not images)

    def test_prompt_never_names_kind_rule_or_control(self, bundle_root, tmp_path):
        adapter = FakeAdapter()
        _run(bundle_root, tmp_path / "out", adapter, variants=[VARIANT["core_targeted_hidden"]])
        for prompt, images in adapter.calls:
            views = prompt.split("## Views", 1)[1]
            for word in ("targeted", "core", "noise", "control"):
                assert word not in views.lower()
            assert [image.name for image in images] == ["view_01.png", "view_02.png", "view_03.png"]

    def test_failed_cell_is_resent(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        failing = FakeAdapter()
        failing.complete = lambda prompt, images: (_ for _ in ()).throw(TimeoutError("timed out"))
        counts, _ = _run(bundle_root, out, failing, variants=[VARIANT["core"]])
        assert counts == {"error": 2}
        again = FakeAdapter()
        counts, _ = _run(bundle_root, out, again, variants=[VARIANT["core"]])
        assert counts == {"ok": 2} and len(again.calls) == 2

    def test_out_dir_inside_bundle_root_is_not_a_source(self, bundle_root):
        out = bundle_root / "eval"
        _run(bundle_root, out, FakeAdapter())
        jobs, _ = run_eval.plan(bundle_root, out, "fake__x", VARIANTS, SETTINGS)
        assert len(jobs) == 8 and all(out not in job.source_dir.parents for job in jobs)

    def test_bundle_root_inside_out_dir_is_read(self, bundle_root):
        jobs, _ = run_eval.plan(bundle_root, bundle_root.parent, "fake__x", VARIANTS, SETTINGS)
        assert len(jobs) == 8 and {job.action for job in jobs} == {"send"}

    def test_out_dir_holds_one_mriqc_version(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        cell = out / run_eval.model_key("fake", "fake-1") / "core" / "sub-01" / "anat"
        assert json.loads((cell / "cell.json").read_text())["mriqc_version"] == "24.0.0"
        other = tmp_path / "other"
        bundle = _bundle("sub-01", flagged=True)
        bundle.acquisition.provenance.mriqc_version = "24.0.2"
        _write_bundle(other / "sub-01" / "anat", bundle)
        with pytest.raises(run_eval.MixedVersionError, match="separate --out_dir"):
            run_eval.plan(other, out, run_eval.model_key("fake", "fake-1"), [VARIANT["core"]], SETTINGS)

    def test_cell_at_another_path_is_checked(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        other = tmp_path / "other"
        bundle = _bundle("sub-99", flagged=True)
        bundle.acquisition.provenance.mriqc_version = "24.0.2"
        _write_bundle(other / "sub-99" / "anat", bundle)
        with pytest.raises(run_eval.MixedVersionError, match="separate --out_dir"):
            run_eval.plan(other, out, run_eval.model_key("other", "model-2"), [VARIANT["core"]], SETTINGS)

    def test_bundle_root_with_two_versions_is_refused(self, bundle_root, tmp_path):
        bundle = _bundle("sub-99", flagged=True)
        bundle.acquisition.provenance.mriqc_version = "24.0.2"
        _write_bundle(bundle_root / "sub-99" / "anat", bundle)
        with pytest.raises(run_eval.MixedVersionError, match="more than one MRIQC version"):
            run_eval.plan(bundle_root, tmp_path / "out", "fake__x", [VARIANT["core"]], SETTINGS)

    def test_cell_without_recorded_version_is_not_checked(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        key = run_eval.model_key("fake", "fake-1")
        for cell in (out / key / "core").glob("*/anat"):
            info = json.loads((cell / "cell.json").read_text())
            info.pop("mriqc_version")
            (cell / "cell.json").write_text(json.dumps(info))
        jobs, _ = run_eval.plan(bundle_root, out, key, [VARIANT["core"]], SETTINGS)
        assert {job.action for job in jobs} == {"kept"}

    @pytest.mark.parametrize("content", ["[]", "null", "3"])
    def test_cell_json_not_an_object_is_resent(self, bundle_root, tmp_path, content):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        key = run_eval.model_key("fake", "fake-1")
        for cell in (out / key / "core").glob("*/anat"):
            (cell / "cell.json").write_text(content)
        jobs, _ = run_eval.plan(bundle_root, out, key, [VARIANT["core"]], SETTINGS)
        assert {job.action for job in jobs} == {"send"}

    def test_results_record_mriqc_version(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        assert {row["mriqc_version"] for row in run_eval.collect(out)} == {"24.0.0"}

    def test_invalid_reply_is_kept(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        bad = FakeAdapter()
        bad.complete = lambda prompt, images: "not json"
        counts, _ = _run(bundle_root, out, bad, variants=[VARIANT["core"]])
        assert counts == {"ok": 2}
        again = FakeAdapter()
        counts, _ = _run(bundle_root, out, again, variants=[VARIANT["core"]])
        assert counts == {"kept": 2} and not again.calls  # a resend would inflate schema validity

    def test_changed_content_is_resent(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        (bundle_root / "sub-01" / "anat" / "views" / "core_axial.png").write_bytes(_png(80, 40))
        again = FakeAdapter()
        counts, _ = _run(bundle_root, out, again, variants=[VARIANT["core"]])
        assert counts == {"kept": 1, "ok": 1}

    def test_missing_view_gives_error_row(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        (bundle_root / "sub-01" / "anat" / "views" / "targeted_noise.png").unlink()
        counts, _ = _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core_targeted_stated"]])
        assert counts == {"ok": 1, "error": 1}
        row = next(r for r in run_eval.collect(out) if r["participant_id"] == "sub-01")
        assert row["status"] == "error" and "staging failed" in row["error"]

    def test_failed_restage_drops_old_result(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _, key = _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core_targeted_stated"]])
        (bundle_root / "sub-01" / "anat" / "views" / "targeted_noise.png").unlink()
        _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core_targeted_stated"]], overwrite=True)
        assert load_feedback(out / key / "core_targeted_stated" / "sub-01" / "anat").status == "error"

    def test_variants_have_distinct_prompt_hashes(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _, key = _run(bundle_root, out, FakeAdapter())
        hashes = {load_feedback(out / key / v.name / "sub-01" / "anat").prompt_hash for v in VARIANTS}
        assert len(hashes) == len(VARIANTS)

    def test_existing_feedback_is_read_not_resent(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter())
        again = FakeAdapter()
        counts, _ = _run(bundle_root, out, again)
        assert counts == {"kept": 8} and again.calls == []
        counts, _ = _run(bundle_root, out, again, overwrite=True)
        assert counts == {"ok": 8} and len(again.calls) == 8

    def test_unsupported_bundle_is_skipped(self, tmp_path):
        root = tmp_path / "bundles"
        bundle = _bundle("sub-03", flagged=False).model_copy(
            update={
                "support": "unsupported",
                "suffix": "PDw",
                "bids_name": "sub-03_ses-01_PDw",
                "context_suffix": None,
                "reference": None,
                "metrics": [
                    m.model_copy(update={"direction_of_concern": "context_dependent", "evidence_strength": "none", "context_category": None})
                    for m in _bundle("sub-03", False).metrics
                ],
            }
        )
        _write_bundle(root / "sub-03", bundle)
        adapter = FakeAdapter()
        key = run_eval.model_key(adapter.name, adapter.model_id)
        jobs, _ = run_eval.plan(root, tmp_path / "out", key, VARIANTS, SETTINGS)
        assert {job.action for job in jobs} == {"skip_unsupported"}
        assert run_eval.run(jobs, adapter) == {"skipped_unsupported": 4}
        assert adapter.calls == []

    def test_unreadable_bundle_reported(self, bundle_root, tmp_path):
        bad = bundle_root / "sub-09"
        bad.mkdir()
        (bad / "bundle.json").write_text("{not json", encoding="utf-8")
        jobs, unreadable = run_eval.plan(bundle_root, tmp_path / "out", "fake__fake-1", VARIANTS, SETTINGS)
        assert unreadable == [bad] and len(jobs) == 8


class LimitAdapter(FakeAdapter):
    """A fake adapter with a reply limit, and optionally other settings, in its settings."""

    def __init__(self, max_tokens=2048, extra=None, **kwargs):
        super().__init__(**kwargs)
        self.max_tokens = max_tokens
        self.extra = extra or {}

    @property
    def settings(self):
        return {**super().settings, "max_tokens": self.max_tokens, **self.extra}


class TestReplyLimit:
    @pytest.fixture
    def cli(self, bundle_root, tmp_path, monkeypatch):
        """Run ``main`` with the openai_compat adapter, answering every request locally."""
        for name in ("OPENAI_BASE_URL", "OPENAI_MODEL"):
            monkeypatch.delenv(name, raising=False)
        monkeypatch.setattr(openai_compat.OpenAICompatAdapter, "_make_client", lambda self: object())
        calls = []

        def complete(self, prompt, images):
            calls.append(self.max_tokens)
            return FakeAdapter().complete(prompt, images)

        monkeypatch.setattr(openai_compat.OpenAICompatAdapter, "complete", complete)
        out = tmp_path / "out"

        def run(*extra):
            calls.clear()
            argv = [str(bundle_root), "--out_dir", str(out), "--adapter", "openai_compat", "--model_id", "llava"]
            assert run_eval.main([*argv, "--base_url", "http://a:8000/v1", "--acknowledge_data_use", *extra]) == 0
            return list(calls), _rows(out / "results.tsv")

        return run

    def test_changed_default_writes_new_cells(self, cli, monkeypatch):
        assert cli("--variants", "core")[0] == [2048, 2048]
        assert cli("--variants", "core")[0] == []
        monkeypatch.setattr(
            openai_compat.OpenAICompatAdapter.__init__,
            "__defaults__",
            tuple(4096 if d == 2048 else d for d in openai_compat.OpenAICompatAdapter.__init__.__defaults__),
        )
        calls, rows = cli("--variants", "core")
        assert calls == [4096, 4096]
        assert sorted(row["max_tokens"] for row in rows) == ["2048", "2048", "4096", "4096"]
        assert len({row["cell_id"] for row in rows}) == 2

    def test_changed_setting_keeps_configurations_apart(self, cli, monkeypatch):
        """A rerun with another setting must not replace some of a cell's replies in place."""
        assert len(cli("--variants", "core")[0]) == 2
        original = openai_compat.OpenAICompatAdapter.settings.fget
        monkeypatch.setattr(openai_compat.OpenAICompatAdapter, "settings", property(lambda self: {**original(self), "temperature": 1}))
        calls, rows = cli("--variants", "core")
        assert len(calls) == 2
        assert len(rows) == 4 and len({row["cell_id"] for row in rows}) == 2

    def test_flag_equal_to_default_shares_cells(self, cli):
        assert cli("--variants", "core")[0] == [2048, 2048]
        assert cli("--variants", "core", "--max_tokens", "2048")[0] == []
        assert cli("--variants", "core", "--max_tokens", "512")[0] == [512, 512]

    def test_iqms_cells_kept_with_iqms_only(self, cli):
        assert len(cli()[0]) == 8
        assert cli("--iqms_only")[0] == []

    @pytest.mark.parametrize("name, default", [("claude", claude.DEFAULT_MAX_TOKENS), ("openai_compat", openai_compat.DEFAULT_MAX_TOKENS)])
    def test_planned_settings_need_no_sdk_endpoint_or_acknowledgement(self, name, default, monkeypatch, tmp_path):
        for variable in ("OPENAI_BASE_URL", "OPENAI_MODEL", "ANTHROPIC_BASE_URL", "CLAUDE_MODEL"):
            monkeypatch.delenv(variable, raising=False)
        monkeypatch.setitem(sys.modules, "anthropic", None)
        monkeypatch.setitem(sys.modules, "openai", None)
        args = run_eval.parse_args([str(tmp_path), "--out_dir", str(tmp_path / "out"), "--adapter", name])
        settings = run_eval.planned_settings(args)
        assert settings["max_tokens"] == default and settings["images"] is True

    def test_changed_settings_are_resent(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        core = [VARIANT["core"]]
        _run(bundle_root, out, LimitAdapter(extra={"temperature": 0}), variants=core)
        assert _run(bundle_root, out, LimitAdapter(extra={"temperature": 0}), variants=core)[0] == {"kept": 2}
        assert _run(bundle_root, out, LimitAdapter(extra={"temperature": 1}), variants=core)[0] == {"ok": 2}

    def test_no_limit_recorded_gives_empty_column(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        assert {row["max_tokens"] for row in run_eval.collect(out)} == {""}


class TestDryRun:
    def test_counts_and_estimate_without_sending(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        jobs, _ = run_eval.plan(bundle_root, out, "fake__fake-1", VARIANTS, SETTINGS)
        summary = run_eval.dry_run_summary(jobs, images=True)
        assert summary["bundles"] == 2 and summary["variants"] == 4 and summary["requests"] == 8
        # 2 bundles x (0 + 2 + 3 + 3) images of 75x40 px = 4 tokens each.
        text_only = run_eval.dry_run_summary(jobs, images=False)["input_tokens_estimate"]
        assert summary["input_tokens_estimate"] - text_only == 2 * 8 * 4
        assert not out.exists()

    def test_png_size(self, tmp_path):
        path = tmp_path / "a.png"
        path.write_bytes(_png(75, 40))
        assert run_eval.png_size(path) == (75, 40)
        path.write_bytes(b"not a png")
        assert run_eval.png_size(path) is None
        assert run_eval.image_tokens(path) == run_eval.IMAGE_TOKENS_FALLBACK

    def test_cli_dry_run_prints_and_writes_nothing(self, bundle_root, tmp_path, capsys):
        out = tmp_path / "out"
        code = run_eval.main([str(bundle_root), "--out_dir", str(out), "--adapter", "claude", "--acknowledge_data_use", "--dry_run"])
        assert code == 0
        printed = capsys.readouterr().out
        assert "requests: 8" in printed and "input_tokens_estimate:" in printed
        assert not out.exists()


class TestCollect:
    def test_one_row_per_scan_and_cell(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _, key = _run(bundle_root, out, FakeAdapter())
        rows = run_eval.collect(out)
        assert len(rows) == 8
        row = next(r for r in rows if r["source_bundle"] == "sub-01/anat" and r["variant"] == "core_targeted_stated")
        assert row["cell_id"] == f"{key}/core_targeted_stated"
        assert (row["adapter"], row["model_id"], row["view_set"], row["reason"]) == ("fake", "fake-1", "core_targeted", "stated")
        assert row["prompt_hash"] and row["status"] == "ok" and row["schema_valid"] == "1"
        assert row["consistency_valid"] == "1" and row["decision"] == "fail" and row["n_views"] == "3"
        assert row["control_scan"] == "0" and row["control_confirmed"] == ""

    def test_control_scan_false_confirmation(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter())
        rows = {r["variant"]: r for r in run_eval.collect(out) if r["participant_id"] == "sub-02"}
        assert {r["control_scan"] for r in rows.values()} == {"1"}
        for variant in ("core_targeted_stated", "core_targeted_hidden"):
            assert (rows[variant]["control_rules"], rows[variant]["control_confirmed"]) == ("noise", "1")
        # Variants without the control view cannot confirm it.
        for variant in ("iqms", "core"):
            assert (rows[variant]["control_rules"], rows[variant]["control_confirmed"]) == ("", "")
        # The clean scan has no flag, so the model's snr_wm flag breaks consistency.
        assert {r["consistency_valid"] for r in rows.values()} == {"0"}
        # A fail on a control scan counts in every variant; the flagged scan has no value.
        assert {r["control_nonpass"] for r in rows.values()} == {"1"}
        assert {r["control_nonpass"] for r in run_eval.collect(out) if r["participant_id"] == "sub-01"} == {""}

    def test_broken_cell_fails_collect(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _, key = _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        (out / key / "core" / "sub-01" / "anat" / "bundle.json").write_text("{")
        broken = []
        assert len(run_eval.collect(out, broken=broken)) == 1 and len(broken) == 1
        assert run_eval.main(["--collect_only", "--out_dir", str(out)]) == 1

    def test_control_confirmed_needs_rule_metric(self):
        assert run_eval.control_confirmed(["cjv"], ["noise"]) is False
        assert run_eval.control_confirmed(["snr_gm"], ["noise"]) is True
        assert run_eval.control_confirmed(["snr_gm"], []) is None

    def test_labels_and_agreement(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        labels_path = tmp_path / "labels.tsv"
        labels_path.write_text("bids_name\tlabel\toriginal_label\nsub-01_ses-01_T1w\tfail\texclude\nsub-02_ses-01_T1w\tpass\taccept\n")
        rows = {r["participant_id"]: r for r in run_eval.collect(out, run_eval.load_labels(labels_path))}
        assert (rows["sub-01"]["label"], rows["sub-01"]["original_label"], rows["sub-01"]["agreement"]) == ("fail", "exclude", "1")
        assert (rows["sub-02"]["label"], rows["sub-02"]["agreement"]) == ("pass", "0")

    def test_labels_skip_blank_and_reject_duplicates(self, tmp_path):
        path = tmp_path / "labels.tsv"
        path.write_text("bids_name\tlabel\nsub-01_ses-01_T1w\tpass\n\t\n\n")
        assert run_eval.load_labels(path) == {"sub-01_ses-01_T1w": ("pass", "")}
        path.write_text("bids_name\tlabel\nsub-01_ses-01_T1w\tpass\nsub-01_ses-01_T1w\tfail\n")
        with pytest.raises(ValueError, match="duplicate"):
            run_eval.load_labels(path)
        path.write_text("bids_name\tlabel\n\tpass\n")
        with pytest.raises(ValueError, match="empty bids_name"):
            run_eval.load_labels(path)

    def test_bad_label_rejected(self, tmp_path):
        path = tmp_path / "labels.tsv"
        path.write_text("bids_name\tlabel\nsub-01_ses-01_T1w\tdoubtful\n")
        with pytest.raises(ValueError, match="doubtful"):
            run_eval.load_labels(path)

    def test_missing_feedback_row(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _, key = _run(bundle_root, out, FakeAdapter(), variants=[VARIANT["core"]])
        (out / key / "core" / "sub-01" / "anat" / "feedback.json").unlink()
        row = next(r for r in run_eval.collect(out) if r["participant_id"] == "sub-01")
        assert row["status"] == "missing" and row["decision"] == ""

    def test_collect_only_cli_writes_tsv(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter())
        assert run_eval.main(["--collect_only", "--out_dir", str(out)]) == 0
        rows = _rows(out / "results.tsv")
        assert len(rows) == 8 and list(rows[0]) == list(run_eval.ROW_FIELDS)

    @staticmethod
    def _set_version(out: Path, pid: str, **version: Any) -> None:
        """Rewrite the version in one participant's ``cell.json`` files; no ``version`` removes it."""
        for cell_file in out.glob(f"*/*/{pid}/anat/cell.json"):
            info = json.loads(cell_file.read_text())
            info.pop("mriqc_version")
            cell_file.write_text(json.dumps({**info, **version}))

    @pytest.mark.parametrize("version", ["24.0.2", None])
    def test_collect_only_refuses_mixed_versions(self, bundle_root, tmp_path, caplog, version):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter())
        self._set_version(out, "sub-02", mriqc_version=version)
        assert run_eval.main(["--collect_only", "--out_dir", str(out)]) == 2
        assert not (out / "results.tsv").exists()
        assert "sub-01" in caplog.text and "sub-02" in caplog.text

    def test_refused_collect_keeps_earlier_results(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter())
        assert run_eval.main(["--collect_only", "--out_dir", str(out)]) == 0
        before = (out / "results.tsv").read_bytes()
        self._set_version(out, "sub-02", mriqc_version="24.0.2")
        assert run_eval.main(["--collect_only", "--out_dir", str(out)]) == 2
        assert (out / "results.tsv").read_bytes() == before

    def test_collect_only_does_not_check_unrecorded_versions(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter())
        self._set_version(out, "sub-02")
        assert run_eval.main(["--collect_only", "--out_dir", str(out)]) == 0
        assert len(_rows(out / "results.tsv")) == 8

    def test_cli_needs_adapter_unless_collect_only(self, tmp_path):
        with pytest.raises(SystemExit):
            run_eval.parse_args([str(tmp_path), "--out_dir", str(tmp_path / "out")])


def _result_row(**values: str) -> dict[str, str]:
    """A results-TSV row with every column blank except ``values``; defaults to one ok reply."""
    row = dict.fromkeys(run_eval.ROW_FIELDS, "")
    row.update(
        bids_name="sub-01_ses-01_T1w",
        suffix="T1w",
        support="supported",
        cell_id="fake__fake-1/core",
        adapter="fake",
        model_id="fake-1",
        variant="core",
        control_scan="0",
        prompt_hash="h1",
        status="ok",
        schema_valid="1",
        consistency_valid="1",
        decision="pass",
    )
    row.update(values)
    return row


class TestReport:
    def test_kappa(self):
        assert report.cohen_kappa([("pass", "pass"), ("fail", "fail")]) == 1.0
        assert report.cohen_kappa([("pass", "pass")] * 3) is None  # chance agreement is 1
        assert report.cohen_kappa([]) is None
        pairs = [("pass", "pass")] * 20 + [("pass", "fail")] * 5 + [("fail", "pass")] * 10 + [("fail", "fail")] * 15
        assert report.cohen_kappa(pairs) == pytest.approx(0.4)

    def test_validity_denominators(self):
        rows = [
            _result_row(),
            _result_row(consistency_valid="0"),
            _result_row(status="ok", schema_valid="0", consistency_valid="", decision=""),
            _result_row(status="error", schema_valid="", consistency_valid="", decision=""),
            _result_row(status="missing", schema_valid="", consistency_valid="", decision=""),
        ]
        s = report.summarize(rows)
        assert (s.rows, s.sent, s.errors, s.missing) == (5, 4, 1, 1)
        assert (s.schema_valid.k, s.schema_valid.n) == (2, 4)
        assert (s.consistency_valid.k, s.consistency_valid.n) == (1, 2)

    def test_agreement_with_and_without_uncertain(self):
        rows = [
            _result_row(decision="pass", label="pass"),
            _result_row(decision="fail", label="pass"),
            _result_row(decision="uncertain", label="fail"),
            _result_row(decision="fail", label="uncertain"),
            _result_row(decision="uncertain", label="uncertain"),
            _result_row(decision="pass", label=""),
        ]
        s = report.summarize(rows)
        assert (s.agreement.k, s.agreement.n) == (2, 5)
        assert (s.agreement_binary.k, s.agreement_binary.n) == (1, 2)

    def test_false_confirmation_only_on_rows_showing_a_control(self):
        rows = [
            _result_row(control_confirmed="1"),
            _result_row(control_confirmed="0"),
            _result_row(control_confirmed=""),
        ]
        s = report.summarize(rows)
        assert (s.false_confirmation.k, s.false_confirmation.n) == (1, 2)
        assert str(report.summarize([_result_row()]).false_confirmation) == "–"

    def test_control_nonpass(self):
        rows = [
            _result_row(control_scan="1", decision="fail", control_nonpass="1"),
            _result_row(control_scan="1", decision="pass", control_nonpass="0"),
            _result_row(decision="fail"),
        ]
        s = report.summarize(rows)
        assert (s.control_nonpass.k, s.control_nonpass.n) == (1, 2)

    def test_support_and_contrast_split(self):
        rows = [
            _result_row(bids_name="a_T1w"),
            _result_row(bids_name="b_FLAIR", suffix="FLAIR", support="fallback"),
            _result_row(bids_name="c_PDw", suffix="PDw", support="unsupported", status="skipped_unsupported", schema_valid=""),
        ]
        text = report.render_report(rows, source_name="results.tsv", source_sha256="0" * 64)
        assert "| fake__fake-1/core | supported | T1w | 1 |" in text
        assert "| fake__fake-1/core | fallback | FLAIR | 1 |" in text
        assert "PDw" not in text
        assert "- **Sample:** 2 scans" in text and "- **Unsupported scans:** 1" in text
        assert "- **Seed:** not recorded" in text

    def test_cells_show_reply_limit(self):
        rows = [_result_row(cell_id="a/core", max_tokens="2048"), _result_row(cell_id="b/core", max_tokens="4096"), _result_row(cell_id="c/core")]
        text = report.render_report(rows, source_name="results.tsv", source_sha256="0" * 64)
        assert "| a/core | fake | fake-1 | 2048 | core |" in text
        assert "| b/core | fake | fake-1 | 4096 | core |" in text
        assert "| c/core | fake | fake-1 | – | core |" in text

    def test_rater_agreement(self, tmp_path):
        path = tmp_path / "raters.tsv"
        path.write_text(
            "bids_name\trater\tlabel\n" "a\tr1\tpass\na\tr2\tpass\n" "b\tr1\tfail\nb\tr2\tuncertain\n" "c\tr1\tpass\nc\tr2\tfail\n" "\t\t\n"
        )
        labels = report.load_rater_labels(path)
        (pair,) = report.rater_agreement(labels, scans={"a", "b"})
        assert (pair.first, pair.second) == ("r1", "r2")
        assert (pair.agreement.k, pair.agreement.n) == (1, 2)
        assert (pair.agreement_binary.k, pair.agreement_binary.n) == (1, 1)

    def test_rater_labels_rejected(self, tmp_path):
        path = tmp_path / "raters.tsv"
        path.write_text("bids_name\trater\tlabel\na\tr1\tdoubtful\n")
        with pytest.raises(ValueError, match="doubtful"):
            report.load_rater_labels(path)
        path.write_text("bids_name\trater\tlabel\na\tr1\tpass\na\tr1\tfail\n")
        with pytest.raises(ValueError, match="duplicate"):
            report.load_rater_labels(path)

    def test_prompt_digest(self):
        assert report.prompt_digest(["b", "a", "a"]) == report.prompt_digest(["a", "b"])
        assert report.prompt_digest(["a"]) != report.prompt_digest(["b"])
        assert report.prompt_digest([""]) == "–"

    def test_report_from_tsv_only(self, bundle_root, tmp_path):
        out = tmp_path / "out"
        _run(bundle_root, out, FakeAdapter())
        labels = tmp_path / "labels.tsv"
        labels.write_text("bids_name\tlabel\nsub-01_ses-01_T1w\tfail\nsub-02_ses-01_T1w\tpass\n")
        assert run_eval.main(["--collect_only", "--out_dir", str(out), "--labels", str(labels)]) == 0
        results = tmp_path / "copy" / "results.tsv"
        results.parent.mkdir()
        results.write_bytes((out / "results.tsv").read_bytes())
        shutil.rmtree(out)  # no bundle, view or feedback file is left
        assert report.main([str(results), "--seed", "7"]) == 0
        text = (results.parent / "report.md").read_text()
        assert "- **Seed:** 7" in text and "- **Sample:** 2 scans (2 labelled, 1 control scans)" in text
        assert text.count("| fake | fake-1 |") == 4
        by_variant = {}
        for row in report.load_results(results):
            by_variant.setdefault(row["variant"], []).append(row)
        stated = report.summarize(by_variant["core_targeted_stated"])
        assert str(stated.agreement) == "1/2 (50.0%)"
        assert str(stated.false_confirmation) == "1/1 (100.0%)"  # the clean scan's control view
        assert str(report.summarize(by_variant["core"]).false_confirmation) == "–"
        assert str(report.summarize(by_variant["core"]).control_nonpass) == "1/1 (100.0%)"

    def test_cli_rejects_missing_columns(self, tmp_path):
        path = tmp_path / "results.tsv"
        path.write_text("bids_name\tstatus\nx\tok\n")
        assert report.main([str(path)]) == 2
