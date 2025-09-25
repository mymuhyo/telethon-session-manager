# Sessions Directory

This directory stores your Telegram session files and related data.

## Structure

```
sessions/
├── your_session1.session      # Telethon session files
├── your_session2.session      # Place your .session files here
├── message_history/            # Message sending history (auto-created)
├── exports/                    # CSV exports and reports (auto-created)
├── logs/                       # Session-specific logs (auto-created)
└── temp/                       # Temporary files (auto-created)
```

## Usage

1. **Add your session files** - Copy your `.session` files to this directory
2. **Check sessions** - Run `python main.py check` to validate
3. **List sessions** - Run `python main.py list` to see all available sessions

## Security

- Keep your session files secure
- Never share session files publicly
- Add this directory to `.gitignore` if using version control
- Use environment variables for sensitive configuration

## File Types

- `.session` files - Telethon session data
- `*_history.json` - Message sending logs
- `*.csv` - Exported member lists
- `*.log` - Session-specific error logs