# Telethon Session Manager

A comprehensive command-line tool for managing multiple Telegram sessions using Telethon library. This tool allows you to check session validity, manage user profiles, send messages, and perform various account management tasks across multiple Telegram accounts.

## Features

- 🔍 **Session Validation**: Check if your Telethon sessions are still active and working
- 👤 **Profile Management**: Update usernames, names, and bio information
- 📨 **Message Handling**: Get recent messages and send messages from any session
- 🎨 **Colorful CLI**: Beautiful colored output for better user experience
- 📊 **Detailed Reports**: Comprehensive session status reports with user information
- ⚡ **Async Operations**: Fast concurrent session processing
- 🔒 **Secure**: Uses environment variables for API credentials

## Installation

### Prerequisites

- Python 3.7 or higher
- Telegram API credentials (API ID and API Hash)

### Setup

1. **Clone or download this project**:
   ```bash
   git clone <repository-url>
   cd telethon-session-manager
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```
   
   Edit the `.env` file and add your Telegram API credentials:
   ```env
   API_ID=your_api_id_here
   API_HASH=your_api_hash_here
   ```

### Getting Telegram API Credentials

1. Go to [my.telegram.org](https://my.telegram.org)
2. Log in with your phone number
3. Go to "API development tools"
4. Create a new application
5. Copy the `API ID` and `API Hash`

## Usage

The tool provides several commands for managing your Telegram sessions:

### Basic Commands

#### Check All Sessions
```bash
python main.py check
```
This command will check all `.session` files in the `sessions/` folder and report their status.

#### List Sessions
```bash
# Simple list
python main.py list

# Detailed information
python main.py list --detailed
```

### Session Management

#### Change Username
```bash
python main.py username <session_name> <new_username>
```
Example:
```bash
python main.py username my_account new_cool_username
```

#### Update Profile
```bash
# Update first name only
python main.py profile <session_name> --first-name "New Name"

# Update multiple fields
python main.py profile <session_name> --first-name "John" --last-name "Doe" --about "Hello world!"
```

### Message Operations

#### Get Recent Messages
```bash
# Get 10 recent messages (default)
python main.py messages <session_name>

# Get specific number of messages
python main.py messages <session_name> --limit 20
```

#### Send Message
```bash
python main.py send <session_name> <target> "Your message here"
```
Examples:
```bash
# Send to username
python main.py send my_account @username "Hello there!"

# Send to phone number
python main.py send my_account +1234567890 "Hello!"

# Send to user ID
python main.py send my_account 123456789 "Hello!"
```

### Advanced Options

#### Verbose Logging
Add `--verbose` or `-v` to any command for detailed logging:
```bash
python main.py check --verbose
```

## Project Structure

```
telethon-session-manager/
├── main.py                 # Main CLI application
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── .gitignore            # Git ignore file
├── README.md             # This file
├── src/                  # Source code
│   ├── session_checker.py # Session validation module
│   └── session_manager.py # Session management module
├── sessions/             # Session files directory
├── logs/                 # Log files directory
├── config/               # Configuration files
└── tests/                # Test files
```

## Configuration

The application uses environment variables for configuration. Copy `.env.example` to `.env` and modify as needed:

| Variable | Description | Default |
|----------|-------------|---------|
| `API_ID` | Telegram API ID | Required |
| `API_HASH` | Telegram API Hash | Required |
| `SESSIONS_FOLDER` | Path to sessions folder | `./sessions` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `LOG_FILE` | Log file path | `./logs/session_manager.log` |
| `CHECK_TIMEOUT` | Session check timeout | `30` |
| `MAX_CONCURRENT_SESSIONS` | Max concurrent operations | `5` |

## Session Files

Place your existing Telethon session files (`.session` files) in the `sessions/` directory. The tool will automatically detect and work with them.

### Session File Naming

- Session files should have `.session` extension
- The filename (without extension) will be used as the session name
- Example: `my_account.session` → session name: `my_account`

## Examples

### Complete Workflow Example

1. **Check all sessions**:
   ```bash
   python main.py check
   ```

2. **List sessions with details**:
   ```bash
   python main.py list --detailed
   ```

3. **Update a profile**:
   ```bash
   python main.py profile user1 --first-name "John" --about "Updated bio"
   ```

4. **Change username**:
   ```bash
   python main.py username user1 john_new_username
   ```

5. **Send a test message**:
   ```bash
   python main.py send user1 @another_user "Hello from session manager!"
   ```

6. **Get recent messages**:
   ```bash
   python main.py messages user1 --limit 5
   ```

## Error Handling

The tool handles various error conditions:

- **Invalid Sessions**: Reports sessions with expired or invalid auth keys
- **Unauthorized Sessions**: Identifies sessions that need re-authentication
- **Rate Limiting**: Automatically reports when Telegram rate limits are hit
- **Network Issues**: Handles connection problems gracefully

## Security Notes

- Never commit your `.env` file or session files to version control
- Session files contain sensitive authentication data
- API credentials should be kept secure
- Use environment variables for sensitive configuration

## Troubleshooting

### Common Issues

1. **"API_ID and API_HASH must be set"**
   - Make sure you've copied `.env.example` to `.env`
   - Verify your API credentials are correct

2. **"No session files found"**
   - Check that your `.session` files are in the `sessions/` folder
   - Verify the file permissions

3. **"Session is not authorized"**
   - The session may have expired or been revoked
   - You may need to re-authenticate the session

4. **Rate limiting errors**
   - Telegram has rate limits for API calls
   - Wait for the specified time before trying again

### Debug Mode

Run any command with `--verbose` for detailed debugging information:
```bash
python main.py check --verbose
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Disclaimer

This tool is for educational and legitimate account management purposes only. Make sure to comply with Telegram's Terms of Service and use responsibly. The developers are not responsible for any misuse of this tool.

## Support

If you encounter issues or have questions:
1. Check the troubleshooting section
2. Run with `--verbose` for detailed logs
3. Create an issue in the repository with error details