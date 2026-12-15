"""Exercise the game checker with local HTML. The checker must never run game code."""

import subprocess
import tempfile
import unittest
from pathlib import Path

CHECKER = (
    Path(__file__).resolve().parents[1]
    / "skills/toby-game/scripts/check-single-html.mjs"
)
PINNED = "https://cdn.jsdelivr.net/npm/three@0.184.0/build/three.module.js"


class GameCheckerTests(unittest.TestCase):
    def check_html(self, html, error=None, emit=None):
        with tempfile.TemporaryDirectory() as directory:
            page = Path(directory) / "game.html"
            page.write_text(html)
            script = page.with_suffix(".js")
            args = ["node", str(CHECKER), str(page)]
            if emit:
                args.extend(["--emit", str(script)])
            result = subprocess.run(
                args, capture_output=True, text=True, timeout=20, check=False
            )
            self.assertEqual(
                result.returncode, int(bool(error)), result.stderr + result.stdout
            )
            if error:
                self.assertIn(error, result.stderr.lower())
            if emit:
                self.assertEqual(script.read_text(), emit)

    def test_module_uses_the_import_map_without_executing_code(self):
        game = 'import * as THREE from "three"; throw Error("never run");'
        self.check_html(
            '<script type="importmap">{"imports":{"three":"' + PINNED + '"}}</script>'
            '<script type="module">' + game + "</script>",
            emit=game,
        )

    def test_each_executable_block_is_checked(self):
        main = "<script>const longerGameScript = 1;</script>"
        for kind in ("text/javascript", "module"):
            self.check_html(main + f'<script type="{kind}">let = ;</script>', "syntax")
        self.check_html(main + "<script>$('ghost')</script>", "ghost")

    def test_data_is_not_executable(self):
        game = "let score = 0;"
        self.check_html(
            '<script type="application/json">{"name":"data only"}</script>'
            f"<script>{game}</script>",
            emit=game,
        )
        self.check_html('<script type="importmap">{}</script>', "inline")
        self.check_html(
            '<script type="importmap">{oops}</script><script>1</script>', "importmap"
        )

    def test_external_versions_must_be_exact(self):
        for url in (
            PINNED.replace("0.184.0", "latest"),
            PINNED.replace("@0.184.0", ""),
            "./local.js",
            "https://example.test/file.js?v=1.2.3",
        ):
            self.check_html(
                f'<script type="module" src="{url}"></script><script>1</script>',
                "pinned",
            )
            self.check_html(f'<script type="module">import "{url}"</script>', "pinned")
            self.check_html(
                '<script type="importmap">{"imports":{"three":"'
                + url
                + '"}}</script><script>1</script>',
                "pinned",
            )
        self.check_html(f'<script type="module">import "{PINNED}"</script>')

    def test_classic_scripts_reject_module_syntax(self):
        self.check_html("<script>export const x = 1;</script>", "syntax")


if __name__ == "__main__":
    unittest.main()
