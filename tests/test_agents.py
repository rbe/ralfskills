#!/usr/bin/env python3
"""The agent files that APM installs into .claude/agents/ of a project."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / ".apm" / "agents"
MODEL_ALIASES = {"opus", "sonnet", "haiku"}
WRITE_TOOLS = ("Edit", "Write", "NotebookEdit")


def agent_files():
    """Each agent file of the collection."""
    return sorted(AGENTS.glob("*.agent.md"))


def frontmatter(path):
    """The frontmatter of an agent file as a dict of strings."""
    text = path.read_text(encoding="utf-8")
    block = text[4 : text.index("\n---", 4)]
    fields = {}
    for line in block.splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


class AgentFilesTest(unittest.TestCase):
    def test_the_collection_ships_the_four_agents(self):
        """id: R-108"""
        names = {path.name.removesuffix(".agent.md") for path in agent_files()}
        self.assertEqual(
            names, {"r-implementer", "r-mechanical", "r-reviewer", "r-log-reader"}
        )

    def test_each_agent_names_itself_and_a_model_alias(self):
        """id: R-108"""
        for path in agent_files():
            fields = frontmatter(path)
            self.assertEqual(
                fields.get("name"), path.name.removesuffix(".agent.md"), path.name
            )
            self.assertTrue(fields.get("description"), path.name)
            self.assertIn(fields.get("model"), MODEL_ALIASES, path.name)

    def test_the_reading_agents_have_no_write_tool(self):
        """id: R-108"""
        for name in ("r-reviewer", "r-log-reader"):
            fields = frontmatter(AGENTS / f"{name}.agent.md")
            if "tools" in fields:
                tools = {tool.strip() for tool in fields["tools"].split(",")}
                self.assertFalse(tools & set(WRITE_TOOLS), name)
            else:
                denied = {tool.strip() for tool in fields["disallowedTools"].split(",")}
                self.assertTrue(set(WRITE_TOOLS) <= denied, name)

    def test_no_skill_folder_holds_an_agent_file(self):
        """id: R-52"""
        for path in (ROOT / "skills").rglob("*.agent.md"):
            self.fail(str(path))


if __name__ == "__main__":
    unittest.main()
