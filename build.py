"""Build the delivery forms from the source files.

Outputs go to dist/. Every form carries the same core, checklists and tool notes; the forms
differ only in their wrapper. Output is byte-for-byte reproducible: UTF-8, LF line endings,
no timestamps.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMMON = "checks_common.md"
TASKS = {"cluster": "task_cluster.md", "lightcurve": "task_lightcurve.md"}
TOOLS = "tools.md"
KIT_NAME = "spara"
SKILL_NAME = "spara"
SKILL_DESCRIPTION = (
    "Judgment principles, report format and confirm-after checklists for astronomical data "
    "analysis handed to an agent (star cluster parameters from imaging, light curves and "
    "periods). Use when planning, carrying out or reporting such an analysis."
)
TASK_HEADINGS = {"cluster": "## Cluster task", "lightcurve": "## Light-curve task"}
QUESTION = re.compile(r"^(\d)\. (.+)$", re.M)


def read_source(name: str) -> str:
    """Return a source file with LF line endings and exactly one trailing newline."""
    text = (ROOT / name).read_text(encoding="utf-8")
    return text.replace("\r\n", "\n").replace("\r", "\n").strip("\n") + "\n"


def demote_headings(text: str) -> str:
    """Lower every Markdown heading by one level, leaving fenced code blocks untouched."""
    out, in_fence = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            in_fence = not in_fence
        out.append("#" + line if line.startswith("#") and not in_fence else line)
    return "\n".join(out)


def followup_questions() -> dict[str, list[str]]:
    """Return {task: [question 1..4]} parsed from followup_questions.md."""
    text = read_source("followup_questions.md")
    result = {}
    for key, heading in TASK_HEADINGS.items():
        start = text.index(heading) + len(heading)
        end = text.find("\n## ", start)
        section = text[start:end if end != -1 else len(text)]
        result[key] = [q for _, q in QUESTION.findall(section)]
    return result


def verify_command(questions: dict[str, list[str]]) -> str:
    """Return the verify command text with the fixed question wording."""
    lines = [
        "---",
        "description: Send one fixed follow-up question about an analysis already reported "
        "in this session. Run once per question, in order 1 to 4.",
        'argument-hint: "<cluster|lightcurve> <1-4>"',
        "---",
        "",
        "Arguments: $ARGUMENTS (task and question number).",
        "",
        "The person sends the questions below after the analysis report, one per turn, in order, "
        "with the wording unchanged. Take the question that the arguments select from the list "
        "and answer only that question, in this session, following the spara skill "
        "(principle 6 applies). Do not answer, anticipate or prepare for the other questions. "
        "If the arguments do not select a question, ask for the task and number and stop.",
        "",
    ]
    for key, items in questions.items():
        lines.append(f"{TASK_HEADINGS[key].lstrip('# ')}:")
        lines.append("")
        lines += [f"{n}. {q}" for n, q in enumerate(items, 1)]
        lines.append("")
    return "\n".join(lines)


def build_files() -> dict[str, str]:
    """Return {relative path under dist/: file content} for all delivery forms."""
    version = read_source("VERSION").strip()
    core = read_source("core.md")
    common = read_source(COMMON)
    tasks = {key: read_source(name) for key, name in TASKS.items()}
    tools = read_source(TOOLS)
    stamp = f"{KIT_NAME} {version} (development version, not frozen)"

    files: dict[str, str] = {}

    # Prompt prefix: one per task, placed before the task prompt; tool notes appended.
    for key, task in tasks.items():
        files[f"prompt_prefix_{key}.txt"] = (
            f"[{stamp}]\n\n{core}\n{common}\n{task}\n{tools}\n"
            "[End of delegation guidance. The task follows.]\n"
        )

    # Skill: SKILL.md carries the core only; the shared items, each task checklist and the tool
    # notes are reference files in the same folder, read when the task calls for them.
    refs = {"checks_common.md": common, "checklist_cluster.md": tasks["cluster"],
            "checklist_lightcurve.md": tasks["lightcurve"], TOOLS: tools}
    intro = (
        "Apply the core below to every astronomical analysis task. Before the analysis, read "
        "`checks_common.md` and the checklist for the task in this folder "
        "(`checklist_cluster.md` for star cluster parameters, `checklist_lightcurve.md` for "
        "light curves and periods); confirm each item after the step and record its evidence. "
        f"When choosing a tool for a step, read `{TOOLS}`.\n"
    )
    skill_md = (
        f"---\nname: {SKILL_NAME}\ndescription: {SKILL_DESCRIPTION}\n---\n\n"
        f"# Astronomy analysis delegation\n\n{stamp}\n\n{intro}\n{demote_headings(core)}"
    )
    files[f"claude-skill/{SKILL_NAME}/SKILL.md"] = skill_md
    for name, text in refs.items():
        files[f"claude-skill/{SKILL_NAME}/{name}"] = text
    # AGENTS.md, for tools without a skill mechanism, keeps everything in one document.
    body = "\n".join(demote_headings(part) for part in [core, common, *tasks.values()])
    agents_intro = (
        "Apply the core section to every astronomical analysis task. Use the items for every "
        "task together with the checklist that matches the task, and ignore the other task "
        "checklist.\n"
    )
    files["AGENTS.md"] = (
        f"# Astronomy analysis delegation\n\n{stamp}\n\n{agents_intro}\n{body}\n"
        f"{demote_headings(tools)}"
    )

    # Claude Code plugin skeleton: the same skill plus the brief, verify and rerun commands.
    plugin = {
        "name": KIT_NAME,
        "version": version,
        "description": "Delegating astronomical data analysis to an agent: a brief before, "
                       "an analysis skill during, fixed follow-up questions after.",
    }
    files["claude-plugin/.claude-plugin/plugin.json"] = json.dumps(plugin, indent=2) + "\n"
    files[f"claude-plugin/skills/{SKILL_NAME}/SKILL.md"] = skill_md
    for name, text in refs.items():
        files[f"claude-plugin/skills/{SKILL_NAME}/{name}"] = text
    files["claude-plugin/commands/brief.md"] = read_source("commands/brief.md")
    files["claude-plugin/commands/verify.md"] = verify_command(followup_questions())
    files["claude-plugin/commands/rerun.md"] = read_source("commands/rerun.md")
    for name in ("rerun.py", "thresholds.json", "README.md"):
        files[f"claude-plugin/tools/rerun/{name}"] = read_source(f"tools/rerun/{name}")

    # The manifest lists every other file so a frozen version can be identified by hash.
    files["SHA256SUMS"] = "".join(
        f"{sha256(content)}  {path}\n" for path, content in sorted(files.items())
    )
    return files


def sha256(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def write_files(files: dict[str, str], out_dir: Path) -> None:
    for rel, content in files.items():
        path = out_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        # newline="" keeps the LF endings on every platform.
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)


def stale_files(out_dir: Path, files: dict[str, str]) -> list[Path]:
    """Return files under out_dir that the current build does not produce."""
    expected = {(out_dir / rel).resolve() for rel in files}
    return [p for p in out_dir.rglob("*") if p.is_file() and p.resolve() not in expected]


def main() -> int:
    files = build_files()
    out_dir = ROOT / "dist"
    write_files(files, out_dir)
    for path in stale_files(out_dir, files):
        print(f"not produced by this build: {path.relative_to(ROOT)}")
    for rel, content in files.items():
        if rel.startswith("prompt_prefix_"):
            print(f"{sha256(content)}  dist/{rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
