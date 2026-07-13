# Installing Patent Translation Proofreading

Install this repository once, then expose the agent-specific package with a
symlink. The repository keeps one canonical shared package and thin
agent-specific wrappers:

- Shared package: `skills/patent-translation-proofreading`
- Codex wrapper: `.codex/skills/patent-translation-proofreading`
- Claude wrapper: `.claude/skills/patent-translation-proofreading`
- OpenCode wrapper: `.opencode/tools`

## Prerequisites

- Git
- Python 3
- `python-docx` for DOCX replacement/extraction
- `pandoc` for proofreading `.docx` files when text conversion is needed
- OpenCode users: Bun and `@opencode-ai/plugin`

## 1. Clone the Repository

```bash
git clone git@gitee.com:hengbo12345/sayHello.git ~/.patent-translation-proofreading
```

If SSH is not configured for Gitee, use HTTPS instead:

```bash
git clone https://gitee.com/hengbo12345/sayHello.git ~/.patent-translation-proofreading
```

## 2. Install for Codex

```bash
mkdir -p ~/.codex/skills
ln -s ~/.patent-translation-proofreading/.codex/skills/patent-translation-proofreading ~/.codex/skills/patent-translation-proofreading
```

Verify:

```bash
ls -la ~/.codex/skills/patent-translation-proofreading
```

Restart Codex so native skill discovery reloads the skill.

## 3. Install for Claude

```bash
mkdir -p ~/.claude/skills
ln -s ~/.patent-translation-proofreading/.claude/skills/patent-translation-proofreading ~/.claude/skills/patent-translation-proofreading
```

Verify:

```bash
ls -la ~/.claude/skills/patent-translation-proofreading
```

Restart Claude Code so skill discovery reloads the skill.

## 4. Install for OpenCode

OpenCode uses this repository as a workspace tool package. For a patent
translation workspace, symlink the OpenCode tools, rules, and scripts into that
workspace:

```bash
cd /path/to/your/patent-workspace
ln -s ~/.patent-translation-proofreading/.opencode .opencode
ln -s ~/.patent-translation-proofreading/skills/patent-translation-proofreading/references/workflow.md AGENTS.md
ln -s ~/.patent-translation-proofreading/skills/patent-translation-proofreading/references/rules rules
ln -s ~/.patent-translation-proofreading/skills/patent-translation-proofreading/scripts scripts
```

Verify:

```bash
ls -la .opencode/tools
ls -la AGENTS.md rules scripts
```

Restart OpenCode after installing the tools.

## Updating

```bash
cd ~/.patent-translation-proofreading
git pull
```

Codex, Claude, and OpenCode update immediately through the symlinks. Restart
the agent if skill discovery metadata does not refresh.

## Uninstalling

Codex:

```bash
rm ~/.codex/skills/patent-translation-proofreading
```

Claude:

```bash
rm ~/.claude/skills/patent-translation-proofreading
```

OpenCode workspace:

```bash
cd /path/to/your/patent-workspace
rm .opencode AGENTS.md rules scripts
```

Optionally delete the clone:

```bash
rm -rf ~/.patent-translation-proofreading
```
