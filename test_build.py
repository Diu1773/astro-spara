"""Checks on the sources and the built delivery forms. Run: python -m unittest test_build -v"""
from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

import build

ITEM = re.compile(r"^- \[([GSCL]\d+[a-z]?)\] .+$", re.M)
ITEM_LINE = re.compile(r"^- \[[GSCL]\d+[a-z]?\] .+$", re.M)
PRINCIPLE = re.compile(r"^\d+\. .+$", re.M)
SKILL_PATHS = [f"claude-skill/{build.SKILL_NAME}/SKILL.md",
               f"claude-plugin/skills/{build.SKILL_NAME}/SKILL.md"]
GUIDANCE_FORMS = ["prompt_prefix_cluster.txt", "prompt_prefix_lightcurve.txt",
                  "AGENTS.md", *SKILL_PATHS]
REQUIRED_REPORT_KEYS = {
    "status", "rule_status", "purpose", "plan", "reproduction", "conventions",
    "header_corrections", "quantities", "checks", "independent_checks", "literature_use",
    "unexpected", "limits", "sources", "rejected_alternatives", "choices", "suggestions",
}
REQUIRED_QUANTITY_KEYS = {
    "name", "unit", "value", "uncertainty", "uncertainty_source", "determinable",
    "candidates", "sample", "assumptions",
}
# Pairs that the conventions list must name, so that each commonly mixed choice is asked for.
CONVENTION_TERMS = ["angular frequency", "half or twice", "log age", "E(B−V)", "R_V",
                    "Vega or AB", "BJD_TDB", "starting at 0 or 1"]


def items(text: str) -> list[str]:
    return ITEM_LINE.findall(text)


def schema(core: str) -> dict:
    return json.loads(re.search(r"```json\n(.+?)\n```", core, re.S).group(1))


def leaves(node):
    """Yield every scalar in a parsed JSON value."""
    if isinstance(node, dict):
        for value in node.values():
            yield from leaves(value)
    elif isinstance(node, list):
        for value in node:
            yield from leaves(value)
    else:
        yield node


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = build.build_files()
        cls.core = build.read_source("core.md")
        cls.common = build.read_source(build.COMMON)
        cls.tasks = {key: build.read_source(name) for key, name in build.TASKS.items()}
        cls.tools = build.read_source(build.TOOLS)

    def test_version(self):
        self.assertEqual(build.read_source("VERSION").strip(), "0.9.0-rc")

    def test_checklist_text_identical_in_all_forms(self):
        common = items(self.common)
        self.assertTrue(common)
        both = list(common)
        for key, task in self.tasks.items():
            self.assertTrue(items(task))
            self.assertEqual(items(self.files[f"prompt_prefix_{key}.txt"]), common + items(task))
            both += items(task)
        self.assertEqual(items(self.files["AGENTS.md"]), both)
        # In the skill folder the checklists are reference files next to SKILL.md.
        for path in SKILL_PATHS:
            folder = path.rsplit("/", 1)[0]
            self.assertEqual(items(self.files[f"{folder}/checks_common.md"]), common, path)
            for key, task in self.tasks.items():
                self.assertEqual(items(self.files[f"{folder}/checklist_{key}.md"]), items(task), path)
            self.assertEqual(items(self.files[path]), [], path)

    def test_shared_items_live_in_one_file(self):
        # Items for every task are written once; task files carry only their own items.
        self.assertTrue(all(i[0] in "GS" for i in ITEM.findall(self.common)))
        for key, task in self.tasks.items():
            prefix = {"cluster": "C", "lightcurve": "L"}[key]
            self.assertTrue(all(i.startswith(prefix) for i in ITEM.findall(task)), key)
        ids = ITEM.findall(self.common) + [i for t in self.tasks.values() for i in ITEM.findall(t)]
        self.assertEqual(len(ids), len(set(ids)))

    def test_items_are_confirm_after(self):
        for text in [self.common, *self.tasks.values()]:
            for line in items(text):
                self.assertIn("] Confirm: ", line)
                self.assertIn(" Evidence: ", line)

    def test_principles_and_schema_identical_in_all_forms(self):
        principles = PRINCIPLE.findall(self.core.split("## Report format")[0])
        self.assertEqual(len(principles), 10)
        block = self.core[self.core.index("```json"):self.core.rindex("```")]
        for path in GUIDANCE_FORMS:
            content = self.files[path]
            for line in principles:
                self.assertIn(line, content, path)
            self.assertIn(block, content, path)
            self.assertIn('"Cannot be determined" does not mean "nothing is there"', content, path)

    def test_schema_has_required_keys(self):
        report = schema(self.core)
        self.assertEqual(set(report), REQUIRED_REPORT_KEYS)
        self.assertEqual(set(report["quantities"][0]), REQUIRED_QUANTITY_KEYS)
        self.assertEqual(set(report["quantities"][0]["sample"]),
                         {"n_used", "n_excluded", "exclusion_rules"})
        self.assertEqual(set(report["checks"][0]), {"item", "done", "evidence"})
        self.assertEqual(report["checks"][0]["done"], "<yes|no|not_applicable>")

    def test_schema_example_holds_placeholders_only(self):
        # No number, boolean or bare word that a model could copy as a real value.
        for value in leaves(schema(self.core)):
            if value is None:
                continue
            self.assertIsInstance(value, str)
            self.assertRegex(value, r"^<[^<>]+>$")

    def test_conventions_list_names_mixed_conventions(self):
        for term in CONVENTION_TERMS:
            self.assertIn(term, self.core, term)

    def test_source_length_limits(self):
        self.assertLessEqual(len(self.core.splitlines()), 75)
        self.assertLessEqual(len(self.common.splitlines()), 45)
        for task in self.tasks.values():
            self.assertLessEqual(len(task.splitlines()), 15)
        self.assertLessEqual(len(self.tools.splitlines()), 60)

    def test_tool_notes_in_every_form(self):
        for key in self.tasks:
            self.assertIn(self.tools, self.files[f"prompt_prefix_{key}.txt"])
        self.assertIn(build.demote_headings(self.tools), self.files["AGENTS.md"])
        for path in SKILL_PATHS:
            self.assertEqual(self.files[path.replace("SKILL.md", build.TOOLS)], self.tools)
            self.assertIn(f"read `{build.TOOLS}`", self.files[path])
            for ref in ("checks_common.md", "checklist_cluster.md", "checklist_lightcurve.md"):
                self.assertIn(f"`{ref}`", self.files[path])

    def test_tool_entries_state_what_was_checked(self):
        sections = re.split(r"^## ", self.tools, flags=re.M)[1:]
        self.assertTrue(sections)
        for section in sections:
            self.assertRegex(section, r"- Checked: .+", section.splitlines()[0])

    def test_skill_frontmatter(self):
        for path in SKILL_PATHS:
            lines = self.files[path].split("\n")
            self.assertEqual(lines[0], "---")
            self.assertEqual(lines[3], "---")
            self.assertEqual(lines[1], f"name: {build.SKILL_NAME}")
            self.assertTrue(lines[2].startswith("description: "))
            # A plain YAML scalar must not contain ": " or " #", and must not start with a quote.
            value = lines[2][len("description: "):]
            self.assertNotRegex(value, r": | #|^[\"'\[{>|*&!%@`]")

    def test_plugin_skeleton(self):
        manifest = json.loads(self.files["claude-plugin/.claude-plugin/plugin.json"])
        self.assertEqual(manifest["name"], build.KIT_NAME)
        self.assertEqual(manifest["version"], build.read_source("VERSION").strip())
        for name in ("brief", "verify", "rerun"):
            text = self.files[f"claude-plugin/commands/{name}.md"]
            self.assertTrue(text.startswith("---\ndescription: "), name)
        self.assertIn("$ARGUMENTS", self.files["claude-plugin/commands/verify.md"])
        self.assertIn("tools/rerun/rerun.py", self.files["claude-plugin/commands/rerun.md"])
        self.assertIn("claude-plugin/tools/rerun/rerun.py", self.files)
        self.assertEqual(self.files["claude-plugin/tools/rerun/rerun.py"], build.read_source("tools/rerun/rerun.py"))

    def test_verify_command_carries_fixed_questions(self):
        questions = build.followup_questions()
        command = self.files["claude-plugin/commands/verify.md"]
        source = build.read_source("followup_questions.md")
        for key, listed in questions.items():
            self.assertEqual(len(listed), 4, key)
            for n, question in enumerate(listed, 1):
                self.assertIn(f"{n}. {question}", source)
                self.assertIn(f"{n}. {question}", command)

    def test_brief_command_asks_purpose_and_undeterminable(self):
        brief = self.files["claude-plugin/commands/brief.md"]
        for word in ("Purpose", "Data", "Outputs", "Undeterminable"):
            self.assertIn(f"{word}: ", brief)

    def test_build_is_deterministic_and_dist_is_current(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            build.write_files(build.build_files(), Path(first))
            build.write_files(build.build_files(), Path(second))
            for rel in self.files:
                data = (Path(first) / rel).read_bytes()
                self.assertEqual(data, (Path(second) / rel).read_bytes(), rel)
                self.assertNotIn(b"\r", data, rel)
                self.assertEqual(data, (build.ROOT / "dist" / rel).read_bytes(),
                                 f"dist/{rel} is stale; run build.py")
        self.assertEqual(build.stale_files(build.ROOT / "dist", self.files), [])


if __name__ == "__main__":
    unittest.main()
