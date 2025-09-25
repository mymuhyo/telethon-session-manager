# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.
``

Repository: telethon-session-manager

Overview
- Purpose: CLI tool to manage multiple Telegram accounts using Telethon. Supports checking session validity, listing sessions, updating profile fields, changing usernames, fetching recent messages, and sending messages.
- Language/Runtime: Python 3.7+
- Entry point: main.py (invoked as a CLI with subcommands)
- Configuration: via .env (dotenv) with required API_ID and API_HASH

Quickstart (development)
- Install dependencies
  - pip install -r requirements.txt
- Configure environment
  - cp .env.example .env
  - Edit .env to set API_ID and API_HASH (required). Optional settings available below.

Commonly used commands
- Run the CLI (help)
  - python main.py -h
- Check all sessions in SESSIONS_FOLDER
  - python main.py check
  - Verbose mode: add --verbose or -v to any command (e.g., python main.py check --verbose)
- List sessions (simple vs. detailed)
  - python main.py list
  - python main.py list --detailed
- Change username for a session
  - python main.py username <session_name> <new_username>
    - Example: python main.py username my_account new_cool_username
- Update profile fields for a session (any subset)
  - python main.py profile <session_name> [--first-name <first>] [--last-name <last>] [--about <text>]
    - Example (multiple fields): python main.py profile user1 --first-name "John" --last-name "Doe" --about "Hello world!"
- Get recent messages (default limit=10)
  - python main.py messages <session_name> [--limit <n>]
- Send a message
  - python main.py send <session_name> <target> "Message text"
    - target may be @username, +1234567890, or a numeric user ID

Environment and configuration
- Managed via dotenv; .env.example documents all keys.
  - Required
    - API_ID: integer Telegram API ID
    - API_HASH: string Telegram API hash
  - Optional (with defaults)
    - SESSIONS_FOLDER=./sessions
    - LOG_LEVEL=INFO
    - LOG_FILE=./logs/session_manager.log
    - CHECK_TIMEOUT=30
    - MAX_CONCURRENT_SESSIONS=5
- Session files
  - Place .session files under SESSIONS_FOLDER (default ./sessions)
  - The filename (without .session) is used as the session_name in commands

Project structure (high level)
- main.py: CLI entrypoint; parses args, loads .env, configures logging, and dispatches to async functions.
- src/session_checker.py: Validates sessions and prints a categorized summary (active/unauthorized/invalid/error). Uses Telethon per-session client to connect and query get_me().
- src/session_manager.py: Management operations built on Telethon and SessionChecker:
  - change_username(session_name, new_username)
  - update_profile(session_name, first_name, last_name, about)
  - get_recent_messages(session_name, limit)
  - send_message(session_name, target, message)
  - list_sessions_with_details() → delegates to SessionChecker

Big-picture architecture
- Configuration flow
  1) load_dotenv() imports environment from .env
  2) get_config() validates API_ID/API_HASH and prepares paths, logging, and concurrency settings
- CLI orchestration
  - argparse establishes subcommands: check, list, username, profile, messages, send
  - For each subcommand, an async function is executed via asyncio.run(...)
  - Logging is configured once (file + console), with --verbose elevating to DEBUG
- Session model
  - Each Telegram account is represented by a Telethon session file on disk: <SESSIONS_FOLDER>/<session_name>.session
  - Operations create a TelegramClient per session_name, connect, perform the action, then disconnect
- Health/reporting
  - SessionChecker enumerates *.session files under SESSIONS_FOLDER and reports status per session, including basic user info for active sessions
- Output UX
  - colorama provides colored, human-readable CLI output for both progress and summaries

Notes for future changes and usage
- Tests: No test suite is currently present in the repository. If tests are added, prefer invoking them via a single command (e.g., pytest) and document any required environment setup.
- CI/Lint: No linters or CI config are in the repo. If you add a linter (e.g., ruff/flake8) or formatter (e.g., black), include their invocation commands and any config files.

Troubleshooting cues (from current UX)
- “API_ID and API_HASH must be set” → Ensure .env exists with valid credentials
- “No session files found” → Ensure *.session files exist under SESSIONS_FOLDER
- “Session is not authorized” or “Auth key is unregistered/expired” → Session may need re-authentication or has been revoked

Reference snippets (paste-ready)
- Install and configure
  - pip install -r requirements.txt
  - cp .env.example .env
- Run common flows
  - python main.py check
  - python main.py list --detailed
  - python main.py profile user1 --first-name "John" --about "Updated bio"
  - python main.py username user1 john_new_username
  - python main.py send user1 @another_user "Hello!"
  - python main.py messages user1 --limit 5
