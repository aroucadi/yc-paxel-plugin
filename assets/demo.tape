Output "assets/demo.gif"
Output "assets/demo.mp4"

Set FontSize 15
Set Width 920
Set Height 520
Set Theme "Catppuccin Mocha"
Set Padding 20

Type "node tests/test_mcp_server.cjs"
Sleep 500ms
Enter
Sleep 2s

Type "py scripts/install.py"
Sleep 500ms
Enter
Sleep 2.5s

Type "echo 'YC Paxel Studio // Live in Antigravity, Claude Code & Codex'"
Sleep 500ms
Enter
Sleep 2s
