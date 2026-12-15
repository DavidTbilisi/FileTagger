# tagmanager-cli has been renamed to filetagger-cli

This name is no longer developed. Install the new one:

```bash
pip install filetagger-cli
```

The command is now `ftag` (was `tm`). This last release (1.9.5) depends on
`filetagger-cli`, so upgrading pulls the new package in, and `tm`, `tagmanager`
and `tm-mcp` keep working while printing a notice to stderr.

To finish moving: `pip uninstall tagmanager-cli`. `ftag` stays installed.

Project: https://github.com/davidtbilisi/FileTagger
