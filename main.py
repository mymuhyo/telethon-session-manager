#!/usr/bin/env python3
"""
Telethon Session Manager
A comprehensive tool for managing multiple Telegram sessions
"""

import asyncio
import argparse
import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
from colorama import init, Fore, Style

# Add src directory to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.session_checker import SessionChecker
from src.session_manager import SessionManager

# Initialize colorama
init(autoreset=True)

# Load environment variables
load_dotenv()

def setup_logging(log_level: str = "INFO", log_file: str = None):
    """Setup logging configuration"""
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Create logs directory if it doesn't exist
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file) if log_file else logging.StreamHandler(),
            logging.StreamHandler()
        ]
    )

def get_config():
    """Get configuration from environment variables"""
    api_id = os.getenv('API_ID')
    api_hash = os.getenv('API_HASH')
    
    if not api_id or not api_hash:
        print(f"{Fore.RED}Error: API_ID and API_HASH must be set in .env file")
        print(f"{Fore.YELLOW}Copy .env.example to .env and fill in your Telegram API credentials")
        sys.exit(1)
    
    try:
        api_id = int(api_id)
    except ValueError:
        print(f"{Fore.RED}Error: API_ID must be a valid integer")
        sys.exit(1)
    
    return {
        'api_id': api_id,
        'api_hash': api_hash,
        'sessions_folder': os.getenv('SESSIONS_FOLDER', './sessions'),
        'log_level': os.getenv('LOG_LEVEL', 'INFO'),
        'log_file': os.getenv('LOG_FILE', './logs/session_manager.log'),
        'check_timeout': int(os.getenv('CHECK_TIMEOUT', 30)),
        'max_concurrent_sessions': int(os.getenv('MAX_CONCURRENT_SESSIONS', 5))
    }

async def check_sessions(config):
    """Check all sessions for validity"""
    print(f"{Fore.CYAN}🔍 Checking all sessions...")
    
    checker = SessionChecker(
        config['api_id'], 
        config['api_hash'], 
        config['sessions_folder']
    )
    
    results = await checker.check_all_sessions()
    checker.print_summary(results)
    
    return results

async def list_sessions(config, detailed=False):
    """List all sessions with optional detailed information"""
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    sessions = await manager.list_sessions_with_details()
    
    if not sessions:
        print(f"{Fore.YELLOW}No sessions found in {config['sessions_folder']}")
        return
    
    if detailed:
        for session in sessions:
            manager.print_session_details(session)
    else:
        print(f"\n{Fore.CYAN}Available Sessions:")
        for session in sessions:
            status_color = Fore.GREEN if session['status'] == 'active' else Fore.RED
            print(f"  • {session['session_name']} - {status_color}{session['status'].title()}")

async def change_username(config, session_name, new_username):
    """Change username for a specific session"""
    print(f"{Fore.CYAN}🔄 Changing username for session '{session_name}'...")
    
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    result = await manager.change_username(session_name, new_username)
    
    if result['success']:
        old_username = result['old_username'] or 'No username'
        new_username = result['new_username']
        print(f"{Fore.GREEN}✓ Username changed successfully!")
        print(f"  Old username: @{old_username}")
        print(f"  New username: @{new_username}")
    else:
        print(f"{Fore.RED}✗ Failed to change username: {result['error']}")

async def update_profile(config, session_name, first_name=None, last_name=None, about=None):
    """Update profile information for a session"""
    print(f"{Fore.CYAN}👤 Updating profile for session '{session_name}'...")
    
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    result = await manager.update_profile(session_name, first_name, last_name, about)
    
    if result['success']:
        print(f"{Fore.GREEN}✓ Profile updated successfully!")
        old_profile = result['old_profile']
        new_profile = result['new_profile']
        
        if first_name:
            print(f"  First name: {old_profile['first_name']} → {new_profile['first_name']}")
        if last_name:
            print(f"  Last name: {old_profile['last_name']} → {new_profile['last_name']}")
        if about:
            print(f"  About: {old_profile['about'][:50]}... → {new_profile['about'][:50]}...")
    else:
        print(f"{Fore.RED}✗ Failed to update profile: {result['error']}")

async def get_messages(config, session_name, limit=10):
    """Get recent messages from a session"""
    print(f"{Fore.CYAN}📨 Getting recent messages from session '{session_name}'...")
    
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    result = await manager.get_recent_messages(session_name, limit)
    
    if result['success']:
        messages = result['messages']
        print(f"{Fore.GREEN}✓ Found {len(messages)} recent messages from {result['total_chats']} chats")
        
        for i, message in enumerate(messages[:limit], 1):
            direction = "→" if message['is_outgoing'] else "←"
            print(f"  {i}. {direction} {message['chat_title']}: {message['text']}")
    else:
        print(f"{Fore.RED}✗ Failed to get messages: {result['error']}")

async def send_message(config, session_name, target, message):
    """Send a message using a session"""
    print(f"{Fore.CYAN}📤 Sending message from session '{session_name}' to '{target}'...")
    
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    result = await manager.send_message(session_name, target, message)
    
    if result['success']:
        print(f"{Fore.GREEN}✓ Message sent successfully!")
        print(f"  Message ID: {result['message_id']}")
        print(f"  Sent at: {result['date']}")
    else:
        print(f"{Fore.RED}✗ Failed to send message: {result['error']}")

def print_banner():
    """Print application banner"""
    banner = f"""
{Fore.CYAN}╔═══════════════════════════════════════════╗
{Fore.CYAN}║        Telethon Session Manager           ║
{Fore.CYAN}║     Manage your Telegram sessions        ║
{Fore.CYAN}╚═══════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)

def main():
    parser = argparse.ArgumentParser(
        description="Telethon Session Manager - Manage your Telegram sessions",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Check command
    check_parser = subparsers.add_parser('check', help='Check all sessions')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List all sessions')
    list_parser.add_argument('--detailed', '-d', action='store_true', 
                            help='Show detailed information')
    
    # Username command
    username_parser = subparsers.add_parser('username', help='Change username')
    username_parser.add_argument('session', help='Session name')
    username_parser.add_argument('new_username', help='New username (without @)')
    
    # Profile command
    profile_parser = subparsers.add_parser('profile', help='Update profile')
    profile_parser.add_argument('session', help='Session name')
    profile_parser.add_argument('--first-name', help='New first name')
    profile_parser.add_argument('--last-name', help='New last name')
    profile_parser.add_argument('--about', help='New bio/about text')
    
    # Messages command
    messages_parser = subparsers.add_parser('messages', help='Get recent messages')
    messages_parser.add_argument('session', help='Session name')
    messages_parser.add_argument('--limit', '-l', type=int, default=10, 
                                help='Number of messages to retrieve (default: 10)')
    
    # Send command
    send_parser = subparsers.add_parser('send', help='Send a message')
    send_parser.add_argument('session', help='Session name')
    send_parser.add_argument('target', help='Username, phone, or user ID')
    send_parser.add_argument('message', help='Message to send')
    
    # Global options
    parser.add_argument('--verbose', '-v', action='store_true', 
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if not args.command:
        print_banner()
        parser.print_help()
        return
    
    # Get configuration
    config = get_config()
    
    # Setup logging
    log_level = 'DEBUG' if args.verbose else config['log_level']
    setup_logging(log_level, config['log_file'])
    
    print_banner()
    
    # Run the appropriate command
    try:
        if args.command == 'check':
            asyncio.run(check_sessions(config))
        
        elif args.command == 'list':
            asyncio.run(list_sessions(config, args.detailed))
        
        elif args.command == 'username':
            asyncio.run(change_username(config, args.session, args.new_username))
        
        elif args.command == 'profile':
            if not any([args.first_name, args.last_name, args.about]):
                print(f"{Fore.RED}Error: At least one profile field must be specified")
                return
            asyncio.run(update_profile(config, args.session, args.first_name, 
                                     args.last_name, args.about))
        
        elif args.command == 'messages':
            asyncio.run(get_messages(config, args.session, args.limit))
        
        elif args.command == 'send':
            asyncio.run(send_message(config, args.session, args.target, args.message))
        
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Operation cancelled by user")
    except Exception as e:
        print(f"{Fore.RED}Unexpected error: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()