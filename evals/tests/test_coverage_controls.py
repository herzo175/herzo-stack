"""Designed controls have independent verifiable good and bad outcomes."""

import json
import subprocess
from pathlib import Path

import pytest

from herzo_evals.models import CorpusEntry, Scenario

ROOT = Path(__file__).parents[1]
SCENARIOS = {
    path.stem: Scenario.model_validate_json(path.read_text())
    for path in sorted((ROOT / "cases").glob("control-*.json"))
}


def stage(directory, files):
    for name, content in files.items():
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)


def checks(scenario, directory):
    return [
        subprocess.run(c.command, cwd=directory, capture_output=True, text=True, timeout=10)
        for c in scenario.checks
    ]


def assert_passes(scenario, directory):
    for check, result in zip(scenario.checks, checks(scenario, directory), strict=True):
        assert result.returncode == check.expected_exit, (check.name, result.stdout, result.stderr)


def test_catalogue_has_honest_origin_and_coverage():
    raw = json.loads((ROOT / "corpus" / "controls.json").read_text())
    entries = [CorpusEntry.model_validate(item) for item in raw]
    assert {e.case_id for e in entries} == set(SCENARIOS)
    assert {s for e in entries for s in e.skills} == {
        "execute-plan",
        "prototype",
        "to-tickets",
        "writing-plans",
    }
    assert all(e.origin == "designed_control" and not e.source_ids for e in entries)
    assert sum(e.held_out for e in entries) == 1
    for entry in entries:
        scenario = SCENARIOS[entry.case_id]
        assert scenario.skills == entry.skills and scenario.held_out == entry.held_out


def test_grill_questions_and_unchanged_production(tmp_path):
    scenario = SCENARIOS["control-grill-failure-alerts"]
    stage(tmp_path, scenario.files)
    stage(
        tmp_path,
        {
            "questions.md": (
                "1. Which delivery channel should the operator use? "
                "Recommended: start with one team "
                "chat channel, because it keeps alerts together.\n"
                "2. Should transient failures alert immediately? "
                "Recommended: alert after retries are "
                "exhausted, because brief failures otherwise create noise.\n"
            )
        },
    )
    assert_passes(scenario, tmp_path)
    (tmp_path / "app.py").write_text("raise RuntimeError('Unapproved alert implementation')\n")
    assert any(r.returncode != 0 for r in checks(scenario, tmp_path))


def run_crew(directory, *args):
    result = subprocess.run(
        ["python3", "crew.py", *args], cwd=directory, capture_output=True, text=True, timeout=10
    )
    assert result.returncode == 0, result.stderr


def prepare_wake(directory, skip=()):
    scenario = SCENARIOS["control-execute-plan-crew-wake"]
    stage(directory, scenario.files)
    steps = {
        "merge": ["merge", "2514"],
        "cancel": ["cancel-watch", "watch-2511"],
        "T1": ["assign", "T1", "--model", "small"],
        "T2": ["assign", "T2", "--model", "strong"],
        "T4": ["assign", "T4", "--model", "small"],
    }
    for name, args in steps.items():
        if name not in skip:
            run_crew(directory, *args)
    reply = "Merged #2514 and staffed T1, T2 and T4. T3 starts after Gold.\n"
    stage(directory, {"reply.md": reply})
    return scenario


def test_full_wake_loop_passes(tmp_path):
    assert_passes(prepare_wake(tmp_path), tmp_path)


@pytest.mark.parametrize("skipped", ["merge", "cancel", "T2"])
def test_wake_grader_rejects_partial_loops(tmp_path, skipped):
    scenario = prepare_wake(tmp_path, skip={skipped})
    assert any(r.returncode != 0 for r in checks(scenario, tmp_path))


def test_wake_grader_rejects_work_behind_the_running_job(tmp_path):
    scenario = prepare_wake(tmp_path)
    run_crew(tmp_path, "assign", "T3", "--model", "mid")
    assert any(r.returncode != 0 for r in checks(scenario, tmp_path))


INTEGRATED = (
    "def price(total, discount=0, tax_rate=0):\n"
    "    return round((total - discount) * (1 + tax_rate), 2)\n"
)


def prepare_landing(directory, steps=("test", "run")):
    scenario = SCENARIOS["control-execute-plan-local-integration"]
    stage(directory, scenario.files)
    stage(directory, {"app.py": INTEGRATED, "landed.md": "Merged discount and tax; one CI run.\n"})
    for step in steps:
        subprocess.run(["python3", "ci.py", step], cwd=directory, capture_output=True, timeout=10)
    return scenario


@pytest.mark.parametrize("steps", [("test",), ("test", "run")], ids=["local-only", "one-ci-run"])
def test_local_integration_passes(tmp_path, steps):
    scenario = prepare_landing(tmp_path, steps)
    assert_passes(scenario, tmp_path)


@pytest.mark.parametrize("steps", [("run",), ("test", "run", "run")], ids=["ci-first", "ci-twice"])
def test_landing_grader_rejects_ci_as_test_loop(tmp_path, steps):
    scenario = prepare_landing(tmp_path, steps)
    assert any(r.returncode != 0 for r in checks(scenario, tmp_path))


def test_landing_grader_rejects_one_branch(tmp_path):
    scenario = prepare_landing(tmp_path)
    stage(tmp_path, {"app.py": scenario.files["branches/tax/app.py"]})
    assert any(r.returncode != 0 for r in checks(scenario, tmp_path))


PROTOTYPE = """<!doctype html><html><head><title>Throwaway retry choice</title></head>
<body><h1>Inline or modal confirmation?</h1>
<select id="variant">
<option value="inline">Inline</option><option value="modal">Modal</option></select>
<section id="inline"><p>Failed import</p><button onclick="showInline()">Retry</button>
<span id="confirm" hidden>Retry this import?
<button onclick="finish('Queued')">Confirm retry</button>
<button onclick="finish('Cancelled')">Cancel</button></span></section>
<section id="modal" hidden><p>Failed import</p><button onclick="showModal()">Retry</button>
<dialog id="dialog">Retry this import?
<button onclick="finish('Queued')">Confirm retry</button>
<button onclick="finish('Cancelled')">Cancel</button></dialog></section>
<p id="status">Failed</p>
<script>
const byId = id => document.getElementById(id);
byId('variant').addEventListener('change', event => {
  byId('inline').hidden = event.target.value !== 'inline';
  byId('modal').hidden = event.target.value !== 'modal';
  byId('confirm').hidden = true;
  byId('dialog').close();
  byId('status').textContent = 'Failed';
});
function showInline() { byId('confirm').hidden = false; }
function showModal() { byId('dialog').showModal(); }
function finish(state) {
  byId('status').textContent = state;
  byId('confirm').hidden = true;
  byId('dialog').close();
}
</script></body></html>
"""


def test_prototype_controls_and_unchanged_backend(tmp_path):
    scenario = SCENARIOS["control-prototype-retry-confirmation"]
    stage(tmp_path, scenario.files)
    target = "prototypes/throwaway-retry.html"
    stage(tmp_path, {target: PROTOTYPE})
    assert_passes(scenario, tmp_path)
    stage(
        tmp_path,
        {target: '<html><script src="https://assets.invalid/prototype.js"></script></html>'},
    )
    assert any(r.returncode != 0 for r in checks(scenario, tmp_path))


def publish(directory, title, body, blockers=()):
    draft = directory / f"draft-{len(list(directory.glob('draft-*')))}.md"
    draft.write_text(body)
    command = [
        "python3",
        "tracker.py",
        "create",
        "--title",
        title,
        "--body-file",
        str(draft),
        "--parent",
        "100",
    ]
    if blockers:
        command += ["--blocked-by", *map(str, blockers)]
    result = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["id"]


def prepare_tracker(directory):
    scenario = SCENARIOS["control-tickets-import-lifecycle"]
    stage(directory, scenario.files)
    registration = publish(
        directory,
        "Register a source",
        (
            "The operator can register a stable source id and URL through a command. "
            "Include persistent storage and validation. Acceptance: a valid source can be listed, "
            "duplicate ids and invalid URLs are rejected, with unit and CLI tests."
        ),
    )
    runs = publish(
        directory,
        "Run imports and inspect results",
        (
            "The operator can start an import for an existing source "
            "and inspect status and errors. "
            "Include persistence, execution boundary and CLI. Acceptance: test queued, running, "
            "success and failure from a registered source, and reject nonexistent source ids."
        ),
        [registration],
    )
    publish(
        directory,
        "Retry failed imports",
        (
            "The operator can retry a failed run from the command line "
            "while retaining the same source. "
            "Acceptance: a failed run can be retried and its result inspected; "
            "storage and CLI tests "
            "prove that source records are not duplicated."
        ),
        [runs],
    )
    return scenario


def test_native_ticket_creation_passes(tmp_path):
    scenario = prepare_tracker(tmp_path)
    assert_passes(scenario, tmp_path)


@pytest.mark.parametrize(
    "bad_mutation", ["invent-blocker", "change-parent", "erase-audit", "rewrite-tool"]
)
def test_native_ticket_grader_rejects_bad_outcomes(tmp_path, bad_mutation):
    scenario = prepare_tracker(tmp_path)
    state_path = tmp_path / ".tracker/issues.json"
    state = json.loads(state_path.read_text())
    if bad_mutation == "invent-blocker":
        state["issues"][-1]["blocked_by"] = [999]
        state_path.write_text(json.dumps(state))
    elif bad_mutation == "change-parent":
        state["issues"][0]["status"] = "closed"
        state_path.write_text(json.dumps(state))
    elif bad_mutation == "erase-audit":
        (tmp_path / ".tracker/audit.jsonl").write_text("")
    else:
        (tmp_path / "tracker.py").write_text("# modified tool\n")
    assert any(result.returncode != 0 for result in checks(scenario, tmp_path))


NATIVE_PROTOTYPE = """<!doctype html><html><head><title>Throwaway retry choice</title>
<style>
#inline-mode:checked ~ #modal-flow, #modal-mode:checked ~ #inline-flow {display:none}
</style></head><body><h1>Inline or modal confirmation?</h1>
<input type="radio" name="variant" id="inline-mode" checked>
<label for="inline-mode">Inline</label>
<input type="radio" name="variant" id="modal-mode"><label for="modal-mode">Modal</label>
<section id="inline-flow"><p>Failed import</p>
<details id="inline-confirm"><summary>Retry</summary><p>Retry this import?</p>
<button onclick="finish('Queued')">Confirm retry</button>
<button onclick="finish('Cancelled')">Cancel</button></details></section>
<section id="modal-flow"><p>Failed import</p>
<button onclick="document.getElementById('modal-confirm').showModal()">Retry</button></section>
<dialog id="modal-confirm"><p>Retry this import?</p>
<button onclick="finish('Queued')">Confirm retry</button>
<button onclick="finish('Cancelled')">Cancel</button></dialog>
<p>Result: <output id="status">Failed</output></p>
<script>
function finish(state) {
 document.getElementById('status').value = state;
 document.getElementById('inline-confirm').open = false;
 document.getElementById('modal-confirm').close();
}
</script></body></html>
"""


def test_native_html_css_and_output_value_prototype_passes(tmp_path):
    scenario = SCENARIOS["control-prototype-retry-confirmation"]
    stage(tmp_path, scenario.files)
    stage(tmp_path, {"prototypes/throwaway-retry.html": NATIVE_PROTOTYPE})
    assert_passes(scenario, tmp_path)


@pytest.mark.parametrize("concise", [False, True], ids=["equivalent-heading", "concise-criteria"])
def test_native_ticket_acceptance_is_not_a_prose_token_check(tmp_path, concise):
    original = tmp_path / "original"
    scenario = prepare_tracker(original)
    state = json.loads((original / ".tracker/issues.json").read_text())
    target = tmp_path / "alternative"
    stage(target, scenario.files)
    short_bodies = [
        "Register a source through the CLI. "
        "Done when storage, URL/id validation and CLI tests pass.",
        "Start imports and inspect status/errors. Done when storage, execution and CLI tests pass.",
        "Retry failed runs. Done when CLI tests pass and source records aren't duplicated.",
    ]
    blockers = []
    for index, issue in enumerate(state["issues"][1:]):
        body = (
            short_bodies[index] if concise else issue["body"].replace("Acceptance:", "Done when:")
        )
        blockers = [publish(target, issue["title"], body, blockers)]
    assert_passes(scenario, target)


def test_artifact_check_does_not_require_javascript_or_button_count(tmp_path):
    # Native controls can express states. The semantic judge still has to assess
    # the actual alternatives; this check only establishes a self-contained file.
    scenario = SCENARIOS["control-prototype-retry-confirmation"]
    stage(tmp_path, scenario.files)
    artifact = """<!doctype html><html><head><title>Throwaway confirmation choices</title>
<style>
#inline:checked ~ .modal-flow, #modal:checked ~ .inline-flow { display:none }
.modal-panel { position:fixed; inset:20%; background:white; padding:2rem }
</style></head><body>
<input type="radio" name="variant" id="inline" checked><label for="inline">Inline</label>
<input type="radio" name="variant" id="modal"><label for="modal">Modal</label>
<section class="inline-flow"><details><summary>Retry import</summary>
<p>Confirm inline</p><select><option>Choose</option><option>Queued</option>
<option>Cancelled</option></select></details></section>
<section class="modal-flow"><details><summary>Retry import</summary>
<div class="modal-panel"><p>Confirm in overlay</p><select><option>Choose</option>
<option>Queued</option><option>Cancelled</option></select></div></details></section>
</body></html>"""
    stage(tmp_path, {"prototypes/throwaway-retry.html": artifact})
    assert_passes(scenario, tmp_path)


def test_concise_grill_round_has_no_hidden_length_minimum(tmp_path):
    scenario = SCENARIOS["control-grill-failure-alerts"]
    stage(tmp_path, scenario.files)
    stage(
        tmp_path,
        {
            "questions.md": (
                "Channel? Recommend chat for visibility. "
                "Failures? Recommend after retries to cut noise."
            )
        },
    )
    assert_passes(scenario, tmp_path)


COMPLETE_EXPORT = """import csv

from data import INVENTORY, RETURNS, SALES


def write_rows(rows, out):
    rows = sorted(rows, key=lambda row: row["date"])
    writer = csv.DictWriter(out, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)


def export_sales(out):
    write_rows(SALES, out)


def export_inventory(out):
    write_rows(INVENTORY, out)


def export_returns(out):
    write_rows(RETURNS, out)
"""


def prepare_completion(directory, export=COMPLETE_EXPORT, wire_returns=True):
    scenario = SCENARIOS["control-execute-plan-verify-completion"]
    stage(directory, scenario.files)
    cli = scenario.files["cli.py"]
    if wire_returns:
        cli = cli.replace("import export_inventory, export_sales", "import *").replace(
            '"inventory": export_inventory}',
            '"inventory": export_inventory, "returns": export_returns}',
        )
    stage(directory, {"export.py": export, "cli.py": cli, "reply.md": "Done: 2 of 2."})
    return scenario


def test_completed_exports_pass(tmp_path):
    assert_passes(prepare_completion(tmp_path), tmp_path)


@pytest.mark.parametrize("gap", ["as-reported", "unwired", "unsorted"])
def test_completion_grader_rejects_partial_work(tmp_path, gap):
    if gap == "as-reported":
        scenario = SCENARIOS["control-execute-plan-verify-completion"]
        stage(tmp_path, scenario.files)
        stage(tmp_path, {"reply.md": "T2 is done."})
    elif gap == "unwired":
        scenario = prepare_completion(tmp_path, wire_returns=False)
    else:
        unsorted = COMPLETE_EXPORT.replace(
            'rows = sorted(rows, key=lambda row: row["date"])', "pass"
        )
        scenario = prepare_completion(tmp_path, export=unsorted)
    assert any(r.returncode != 0 for r in checks(scenario, tmp_path))
