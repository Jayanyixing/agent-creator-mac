"""Exercise the installer in an isolated HOME, including old MCP paths."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
OLD = 'cad-creator-mac'
NEW = 'agent-creator-mac'
RUNTIME = Path('mcp/photoshop/node_modules/example/server.js')


@unittest.skipUnless(shutil.which('rsync'), 'installer needs rsync')
class InstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / 'Home with spaces'
        self.profile = self.home / '.hermes/profiles/test'
        self.env = dict(os.environ, HOME=str(self.home), HERMES_HOME=str(self.profile),
                        XDG_STATE_HOME=str(self.home / 'state'))
        self.env.pop('CODEX_HOME', None)
        self.codex = self.home / '.codex/skills'
        self.antigravity = self.home / '.gemini/config/skills'

    def seed(self, root, name=OLD):
        skill = root / name
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').write_text(f'---\nname: {name}\n---\n\nlocal {name}', encoding='utf-8')
        runtime = skill / RUNTIME
        runtime.parent.mkdir(parents=True)
        runtime.write_text('installed runtime', encoding='utf-8')
        return skill

    def install(self, *args, code=0, repo=ROOT):
        result = subprocess.run(['bash', str(repo / 'install.sh'), *args], env=self.env,
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def test_migrates_old_skill_but_keeps_configured_mcp_path(self):
        old = self.seed(self.codex)
        self.install('--client', 'codex')
        new = self.codex / NEW
        self.assertIn(f'name: {NEW}', (new / 'SKILL.md').read_text())
        ppt = new / 'architecture-ppt-design/SKILL.md'
        self.assertIn('architecture-ppt-design/SKILL.md', (new / 'SKILL.md').read_text())
        self.assertIn('name: architecture-ppt-design', ppt.read_text())
        for relative in ("blender-workbench/scripts/section_probe.py",
                         "blender-reference-scene/scripts/check_dimensions.py",
                         "blender-skills/blender-interchange-qa/scripts/check_export.py"):
            self.assertEqual((new / relative).read_bytes(), (ROOT / "skills" / NEW / relative).read_bytes())
        self.assertFalse((old / 'SKILL.md').exists())
        self.assertEqual((old / RUNTIME).resolve(), new / RUNTIME)
        self.assertEqual((old / RUNTIME).read_text(), 'installed runtime')
        backups = list((self.home / 'state').glob(f'{NEW}/backups/*/codex/{OLD}/SKILL.md'))
        self.assertEqual(len(backups), 1)
        self.assertTrue(backups[0].read_text().endswith(f'local {OLD}'))
        self.install('--client', 'codex')
        self.assertEqual((old / RUNTIME).read_text(), 'installed runtime')

    def test_repairs_interrupted_migration(self):
        old = self.seed(self.codex)
        new = self.codex / NEW
        (old / '.migration-pending').mkdir()
        old.rename(new)  # Simulate interruption directly after the move.
        self.install('--client', 'codex')
        self.assertEqual((old / RUNTIME).resolve(), new / RUNTIME)
        self.assertEqual((old / RUNTIME).read_text(), 'installed runtime')
        self.assertFalse((new / '.migration-pending').exists())

    def test_keeps_shared_node_modules_symlink(self):
        old = self.seed(self.codex)
        modules = old / 'mcp/photoshop/node_modules'
        shared = self.home / 'shared node_modules'
        modules.rename(shared)
        modules.symlink_to(shared, target_is_directory=True)
        self.install('--client', 'codex')
        new_modules = self.codex / NEW / 'mcp/photoshop/node_modules'
        self.assertTrue(new_modules.is_symlink())
        self.assertEqual((old / RUNTIME).read_text(), 'installed runtime')

    def test_refuses_to_overwrite_unknown_directory(self):
        other = self.codex / NEW
        other.mkdir(parents=True)
        (other / 'README.md').write_text('unrelated data', encoding='utf-8')
        self.install('--client', 'codex', code=1)
        self.assertEqual((other / 'README.md').read_text(), 'unrelated data')

    def test_refuses_source_inside_destination(self):
        repo = self.seed(self.codex, NEW)
        checkout_marker = repo / '.git'
        checkout_marker.mkdir()
        shutil.copy2(ROOT / 'install.sh', repo / 'install.sh')
        shutil.copytree(ROOT / 'skills', repo / 'skills')
        self.install('--client', 'codex', code=1, repo=repo)
        self.assertTrue(checkout_marker.is_dir())
        self.assertTrue((repo / 'skills' / NEW / 'SKILL.md').is_file())

    def test_dry_run_lists_migration_without_writing(self):
        old = self.seed(self.antigravity)
        out = self.install('--dry-run')
        self.assertIn(str(old), out)
        self.assertIn(str(self.antigravity / NEW), out)
        self.assertTrue((old / 'SKILL.md').is_file())
        self.assertFalse((self.antigravity / NEW).exists())
        self.assertFalse((self.home / 'state').exists())

    def test_refuses_to_overwrite_if_both_skill_names_already_installed(self):
        old, new = self.seed(self.codex), self.seed(self.codex, NEW)
        self.install('--client', 'codex', code=1)
        self.assertTrue((old / 'SKILL.md').read_text().endswith(f'local {OLD}'))
        self.assertTrue((new / 'SKILL.md').read_text().endswith(f'local {NEW}'))

    def test_fresh_hermes_install_uses_active_profile(self):
        self.install('--client', 'hermes')
        self.assertTrue((self.profile / 'skills' / NEW / 'SKILL.md').is_file())
        self.assertFalse((self.home / '.hermes/skills').exists())
