# file-organizer

CLI tool to automatically organize files in directories by type, date, or custom rules.

## Features

- Organize files by extension (images, videos, documents, etc.)
- Organize files by modification date (year/month)
- Custom rules via YAML config
- Dry-run mode to preview changes
- Recursive directory scanning
- Rich terminal output with statistics
- Conflict resolution (auto-rename duplicates)

## Installation

```bash
pip install file-organizer
```

Or from source:

```bash
git clone https://github.com/yourname/file-organizer
cd file-organizer
pip install -e .
```

## Usage

```bash
# Organize files in current directory
file-organizer organize

# Dry run (preview only)
file-organizer organize --dry-run

# Organize by date instead of type
file-organizer organize --by-date

# Scan without organizing
file-organizer scan ~/Downloads

# Show available categories
file-organizer categories

# Create default rules config
file-organizer init .
```

## Configuration

Create a `file-organizer-rules.yaml`:

```yaml
rules:
  images:
    - .jpg
    - .png
    - .gif
  documents:
    - .pdf
    - .docx
```

## License

MIT