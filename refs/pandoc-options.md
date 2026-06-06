# Pandoc Options Reference

This document lists the Pandoc options used in the translation workflow.

## Options Used

### Word → Markdown

```bash
pandoc input.docx -t markdown -o output.md --extract-media=./media --quiet
```

- `-t markdown`: Output format is Markdown
- `--extract-media=./media`: Extract embedded images to media directory
- `--quiet`: Suppress progress messages

### Markdown → Word

```bash
pandoc input.md -f markdown -o output.docx --quiet
```

- `-f markdown`: Input format is Markdown
- `--quiet`: Suppress progress messages

## Other Useful Options

### Customizing Output

```bash
pandoc input.md -f markdown -o output.docx --standalone --toc
```

- `--standalone`: Produce a standalone document (with headers/footers)
- `--toc`: Include table of contents

### Image Handling

```bash
pandoc input.md -f markdown -o output.docx --extract-media=./media
```

Images embedded in Markdown as `
![alt text](path/to/image.png)
` will be extracted to the media directory.

## Troubleshooting

### Images Not Appearing
- Ensure image paths are relative to the media directory
- Check that `--extract-media` is used during Word → Markdown conversion

### Formatting Issues
- Use `--standalone` for proper document structure
- Check Markdown syntax for complex tables