"""tagmanager-cli is now filetagger-cli: the old commands forward to the new ones."""
import sys

NOTICE = ("tagmanager-cli is now filetagger-cli and `tm` is now `ftag` (already installed). "
          "You can remove the old name: pip uninstall tagmanager-cli")


def main():
    print(NOTICE, file=sys.stderr)  # stderr, so `tm ... --json` output stays clean
    from filetagger.cli import main as ftag
    return ftag()


def mcp():
    print(NOTICE, file=sys.stderr)  # stdout is the MCP channel
    from filetagger.mcp_server.server import main as serve
    return serve()
