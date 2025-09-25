# Contributing to Telethon Session Manager

Thank you for your interest in contributing to the Telethon Session Manager! This document provides guidelines and information for contributors.

## 🚀 Getting Started

### Prerequisites

- Python 3.7 or higher
- Basic knowledge of asyncio and Telethon
- Understanding of Telegram API concepts

### Development Setup

1. **Fork and clone the repository**
```bash
git clone https://github.com/your-username/telethon-session-manager.git
cd telethon-session-manager
```

2. **Create a virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up configuration**
```bash
cp .env.example .env
# Edit .env with your Telegram API credentials
```

5. **Run tests**
```bash
python -m pytest tests/
```

## 🎯 How to Contribute

### Reporting Issues

Before creating an issue, please:

1. **Search existing issues** to avoid duplicates
2. **Use the issue templates** when available
3. **Provide clear reproduction steps**
4. **Include system information** (Python version, OS, etc.)

### Feature Requests

When suggesting new features:

1. **Explain the use case** - why is this needed?
2. **Describe the solution** - how should it work?
3. **Consider alternatives** - are there other approaches?
4. **Check feasibility** - is it technically possible?

### Pull Requests

#### Before You Start

1. **Open an issue** to discuss major changes
2. **Check existing PRs** to avoid duplicates
3. **Read the code style guidelines** below

#### PR Process

1. **Create a feature branch**
```bash
git checkout -b feature/your-feature-name
```

2. **Make your changes**
   - Write clean, documented code
   - Add tests for new functionality
   - Update documentation as needed

3. **Test your changes**
```bash
python main.py check  # Basic functionality test
python -m pytest tests/  # Run test suite
```

4. **Commit your changes**
```bash
git add .
git commit -m "feat: add your feature description"
```

5. **Push and create PR**
```bash
git push origin feature/your-feature-name
```

## 📝 Code Style Guidelines

### Python Style

- **Follow PEP 8** for code formatting
- **Use type hints** for function parameters and returns
- **Write docstrings** for all public functions and classes
- **Use descriptive variable names**

#### Example:
```python
async def send_message(self, session_name: str, target: Union[str, int], 
                      message: str, delay: int = 0) -> Dict[str, Any]:
    """
    Send a message using a session with enhanced features
    
    Args:
        session_name: Name of the session file
        target: Username, phone number, or user ID
        message: Message text to send
        delay: Delay in seconds before sending
        
    Returns:
        Dict with operation result
    """
```

### Error Handling

- **Always handle exceptions** appropriately
- **Use specific exception types** when possible
- **Log errors** with appropriate levels
- **Return consistent error formats**

#### Example:
```python
try:
    result = await dangerous_operation()
    return {'success': True, 'data': result}
except SpecificError as e:
    self.logger.error(f"Specific error in operation: {e}")
    return {'success': False, 'error': str(e)}
except Exception as e:
    self.logger.error(f"Unexpected error: {e}")
    return {'success': False, 'error': 'Internal error occurred'}
```

### Async/Await

- **Use async/await** consistently
- **Don't block the event loop** with synchronous operations
- **Handle concurrent operations** properly with semaphores
- **Clean up resources** in finally blocks

## 🧪 Testing Guidelines

### Writing Tests

- **Write tests** for all new functionality
- **Use descriptive test names**
- **Test both success and failure cases**
- **Mock external dependencies** (Telegram API calls)

#### Example:
```python
async def test_send_message_success():
    """Test successful message sending"""
    manager = SessionManager(12345, "test_hash")
    
    with patch('telethon.TelegramClient') as mock_client:
        mock_client.return_value.send_message.return_value = Mock(id=123)
        
        result = await manager.send_message("test", "@user", "Hello")
        
        assert result['success'] is True
        assert result['message_id'] == 123
```

### Test Categories

1. **Unit tests** - Test individual functions
2. **Integration tests** - Test component interactions
3. **End-to-end tests** - Test complete workflows

## 📚 Documentation

### Code Documentation

- **Write clear docstrings** for all public APIs
- **Include usage examples** where helpful
- **Document complex algorithms**
- **Keep README.md updated**

### Commit Messages

Use conventional commit format:

- `feat:` - New features
- `fix:` - Bug fixes  
- `docs:` - Documentation changes
- `style:` - Code style changes
- `refactor:` - Code refactoring
- `test:` - Test additions/changes
- `chore:` - Maintenance tasks

#### Examples:
```
feat: add bulk message sending functionality
fix: resolve session timeout issue in check command
docs: update installation instructions
refactor: improve error handling in session manager
```

## 🔒 Security Considerations

### Session Files

- **Never commit** session files to Git
- **Handle session data** securely in code
- **Validate inputs** to prevent injection attacks
- **Use secure defaults** for configuration

### API Credentials

- **Use environment variables** for API keys
- **Never hardcode** sensitive information
- **Validate credentials** before use
- **Handle authentication errors** gracefully

## 🚦 Release Process

### Version Numbering

We use [Semantic Versioning](https://semver.org/):

- **MAJOR** version for incompatible API changes
- **MINOR** version for backwards-compatible functionality
- **PATCH** version for backwards-compatible bug fixes

### Release Checklist

- [ ] Update version number
- [ ] Update CHANGELOG.md
- [ ] Run full test suite
- [ ] Update documentation
- [ ] Create release tag
- [ ] Publish release notes

## 🆘 Getting Help

- **Discord/Telegram** - Join our community channels
- **GitHub Issues** - For bugs and feature requests
- **GitHub Discussions** - For questions and ideas
- **Email** - For security-related issues

## 🏆 Recognition

Contributors will be:

- **Listed in README.md** - All contributors
- **Mentioned in releases** - Significant contributions
- **Invited to maintainer team** - Outstanding contributors

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to Telethon Session Manager!** 🚀