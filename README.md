# 🚀 Telethon Session Manager v2.0

**Advanced Telegram Automation Tool** - Professional-grade CLI for managing multiple Telegram sessions with bulk operations and group management.

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue.svg)](https://python.org)
[![Telethon](https://img.shields.io/badge/Telethon-1.35%2B-green.svg)](https://telethon.readthedocs.io)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## ✨ Features

### 🔧 Core Features
- **Multi-Session Management** - Handle unlimited Telegram accounts
- **Session Health Monitoring** - Real-time status checking and validation
- **Bulk Operations** - Mass message sending and group joining
- **Performance Optimized** - Concurrent processing with intelligent rate limiting
- **Advanced Error Handling** - Graceful failure recovery and retry mechanisms

### 📱 Session Operations
- ✅ **Session Validation** - Check authorization status
- 🔄 **Username Management** - Change usernames programmatically  
- 👤 **Profile Updates** - Modify names, bio, and profile info
- 📜 **Message History** - Track all sent messages with detailed logs
- 🧹 **Data Cleanup** - Automatic old data removal

### 🚀 Bulk Operations
- 📤 **Bulk Messaging** - Send messages to multiple targets from multiple accounts
- 🏘️ **Group Management** - Join groups/channels with multiple sessions
- 👥 **Member Extraction** - Export group member lists to CSV
- ⚡ **Concurrent Processing** - High-performance parallel execution
- 🎯 **Smart Delays** - Intelligent rate limit avoidance

### 🛡️ Security & Safety
- 🔐 **Rate Limit Protection** - Automatic flood control
- 🛡️ **Error Recovery** - Robust exception handling
- 📊 **Performance Monitoring** - Real-time statistics tracking
- 🔄 **Graceful Shutdown** - Safe operation interruption
- 📝 **Comprehensive Logging** - Detailed operation logs

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/your-repo/telethon-session-manager.git
cd telethon-session-manager

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\\Scripts\\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy example configuration
cp .env.example .env

# Edit configuration with your API credentials
nano .env
```

**Required Settings:**
```env
API_ID=your_telegram_api_id
API_HASH=your_telegram_api_hash
```

> 🔑 **Get API credentials** from [https://my.telegram.org/apps](https://my.telegram.org/apps)

### 3. Add Session Files

Place your `.session` files in the `./sessions/` directory:
```
sessions/
├── account1.session
├── account2.session
└── account3.session
```

## 📖 Usage Guide

### Basic Commands

#### Check All Sessions
```bash
# Quick check
python main.py check

# Detailed output
python main.py check --verbose
```

#### List Sessions
```bash
# Simple list
python main.py list

# Detailed information
python main.py list --detailed
```

#### Send Message
```bash
# Basic message
python main.py send session_name @username "Hello there!"

# With delay
python main.py send session_name @username "Hello!" --delay 5
```

### Advanced Operations

#### Bulk Group Join
```bash
# Join with all active sessions
python main.py bulk-join "https://t.me/example_group"

# Use specific sessions from file
python main.py bulk-join "https://t.me/example_group" --sessions-file selected_sessions.txt

# Custom delay settings
python main.py bulk-join "https://t.me/example_group" --delay 10 --no-randomize
```

#### Message History
```bash
# View recent messages
python main.py history session_name

# More entries
python main.py history session_name --limit 50
```

#### Performance Statistics
```bash
# Show current stats
python main.py stats

# Cleanup old data
python main.py cleanup --days 30
```

## 🔧 Advanced Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `API_ID` | Telegram API ID | **Required** |
| `API_HASH` | Telegram API hash | **Required** |
| `SESSIONS_FOLDER` | Directory for session files | `./sessions` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `LOG_FILE` | Log file location | `./logs/session_manager.log` |
| `MAX_CONCURRENT_SESSIONS` | Concurrent operations limit | `5` |
| `CHECK_TIMEOUT` | Session check timeout (seconds) | `30` |

### Performance Tuning

#### Concurrency Settings
```env
# Increase for faster operations (higher rate limit risk)
MAX_CONCURRENT_SESSIONS=10

# Decrease for safer operations
MAX_CONCURRENT_SESSIONS=2
```

#### Rate Limiting
```env
# Custom delays between operations
DEFAULT_BULK_DELAY=10

# Auto cleanup interval
AUTO_CLEANUP_DAYS=15
```

## 📊 Session Files Management

### Session File Formats
- **Standard Telethon** - `.session` files from official Telethon
- **Multiple Sources** - Import from various Telegram clients
- **Validation** - Automatic session integrity checking

### File Organization
```
sessions/
├── message_history/     # Message logs per session
│   ├── session1_history.json
│   └── session2_history.json
├── exports/            # CSV exports and reports
├── logs/              # System logs
└── temp/              # Temporary files
```

## 🛡️ Security Best Practices

### Rate Limiting
- **Default delays**: 5+ seconds between operations
- **Random variations**: ±50% delay randomization
- **Flood detection**: Automatic backoff on rate limits
- **Session distribution**: Spread operations across accounts

### Safe Operations
```bash
# Conservative bulk join (recommended)
python main.py bulk-join "https://t.me/group" --delay 15

# Safe message sending
python main.py send session @user "message" --delay 3

# Monitor with verbose logging
python main.py bulk-join "https://t.me/group" --verbose
```

### Error Handling
- **Automatic retries** on temporary failures
- **Graceful degradation** on permanent errors
- **Session validation** before operations
- **Comprehensive logging** of all activities

## 🔍 Troubleshooting

### Common Issues

#### 1. "Session is not authorized"
```bash
# Check session status
python main.py check

# Re-authenticate in original client if needed
```

#### 2. "Rate limited" errors
```bash
# Use longer delays
python main.py bulk-join "https://t.me/group" --delay 30

# Reduce concurrent operations
export MAX_CONCURRENT_SESSIONS=2
```

#### 3. "No sessions found"
```bash
# Verify session files location
ls -la sessions/

# Check configuration
python main.py list
```

#### 4. Import/dependency errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Check Python version
python --version  # Should be 3.7+
```

### Debug Mode
```bash
# Enable verbose logging
python main.py command --verbose

# Check logs
tail -f logs/session_manager.log
```

## 📈 Performance Metrics

### Benchmarks
- **Session validation**: ~2 seconds per session
- **Message sending**: ~1-3 seconds per message
- **Group joining**: ~5-10 seconds per join
- **Concurrent operations**: Up to 5x speedup with proper settings

### Optimization Tips
1. **Use SSD storage** for session files
2. **Increase concurrency** for trusted networks
3. **Monitor rate limits** in logs
4. **Regular cleanup** of old data
5. **Batch operations** when possible

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Development Setup
```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/

# Code formatting
python -m black .
python -m isort .
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for educational and legitimate automation purposes only. Users are responsible for complying with:

- **Telegram Terms of Service**
- **Local laws and regulations**  
- **Rate limiting guidelines**
- **Privacy and consent requirements**

**Use responsibly and ethically!**

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/your-repo/telethon-session-manager/issues)
- **Documentation**: This README and inline code documentation
- **Community**: [Telegram Group](https://t.me/your_support_group) (if available)

## 📚 Additional Resources

- [Telethon Documentation](https://docs.telethon.dev/)
- [Telegram API Documentation](https://core.telegram.org/api)
- [Python Asyncio Guide](https://docs.python.org/3/library/asyncio.html)

---

**Made with ❤️ for the Telegram automation community**

*Version 2.0 - Optimized & Enhanced*