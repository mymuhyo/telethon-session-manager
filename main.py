#!/usr/bin/env python3
"""
Optimized Telethon Session Manager CLI
High-performance CLI for managing multiple Telegram sessions
"""

import asyncio
import argparse
import os
import sys
import logging
import signal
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

# Global variables for graceful shutdown
current_operation = None
shutdown_requested = False


def signal_handler(signum, frame):
    """Handle graceful shutdown on SIGINT/SIGTERM"""
    global shutdown_requested
    shutdown_requested = True
    print(f"\n{Fore.YELLOW}⚠️  Shutdown requested. Waiting for current operation to complete...")
    if current_operation:
        current_operation.cancel()


def setup_logging(log_level: str = "INFO", log_file: str = None, verbose: bool = False):
    """Setup optimized logging configuration"""
    level = getattr(logging, log_level.upper(), logging.INFO)
    if verbose:
        level = logging.DEBUG
    
    # Create logs directory if it doesn't exist
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    handlers = []
    
    # File handler
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        handlers.append(file_handler)
    
    # Console handler (only for errors unless verbose)
    if verbose or level >= logging.ERROR:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
        handlers.append(console_handler)
    
    logging.basicConfig(
        level=level,
        handlers=handlers,
        force=True
    )


def get_config():
    """Get configuration from environment variables with validation"""
    api_id = os.getenv('API_ID')
    api_hash = os.getenv('API_HASH')
    
    if not api_id or not api_hash:
        print(f"{Fore.RED}❌ Error: API_ID and API_HASH must be set in .env file")
        print(f"{Fore.YELLOW}💡 Copy .env.example to .env and fill in your Telegram API credentials")
        sys.exit(1)
    
    try:
        api_id = int(api_id)
        if api_id <= 0:
            raise ValueError("API_ID must be positive")
    except ValueError:
        print(f"{Fore.RED}❌ Error: API_ID must be a valid positive integer")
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


async def check_sessions(config, verbose=False):
    """Check all sessions for validity with progress tracking"""
    print(f"{Fore.CYAN}🔍 Checking all sessions...")
    
    checker = SessionChecker(
        config['api_id'], 
        config['api_hash'], 
        config['sessions_folder']
    )
    
    try:
        results = await checker.check_all_sessions()
        checker.print_summary(results)
        return results
    except Exception as e:
        print(f"{Fore.RED}❌ Error during session check: {e}")
        return []


async def list_sessions(config, detailed=False):
    """List all sessions with optional detailed information"""
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    try:
        sessions = await manager.list_sessions_with_details()
        
        if not sessions:
            print(f"{Fore.YELLOW}📭 No sessions found in {config['sessions_folder']}")
            return
        
        if detailed:
            print(f"{Fore.CYAN}📋 Detailed Session Information:")
            for session in sessions:
                _print_session_details(session)
        else:
            print(f"\n{Fore.CYAN}📱 Available Sessions ({len(sessions)}):")
            active_count = sum(1 for s in sessions if s['status'] == 'active')
            print(f"{Fore.GREEN}✓ Active: {active_count} | {Fore.RED}✗ Inactive: {len(sessions) - active_count}")
            print()
            
            for session in sessions:
                status_icon = "✓" if session['status'] == 'active' else "✗"
                status_color = Fore.GREEN if session['status'] == 'active' else Fore.RED
                
                user_info = ""
                if session['status'] == 'active' and 'user_info' in session:
                    user = session['user_info']
                    name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
                    username = f"@{user['username']}" if user.get('username') else 'No username'
                    user_info = f" - {name} ({username})"
                
                print(f"  {status_color}{status_icon} {session['session_name']}{user_info}")
    
    except Exception as e:
        print(f"{Fore.RED}❌ Error listing sessions: {e}")


def _print_session_details(session_info):
    """Print detailed information about a session"""
    name = session_info['session_name']
    status = session_info['status']
    
    print(f"\n{Fore.CYAN}═══ {name.upper()} ═══")
    
    if status == 'active':
        user_info = session_info['user_info']
        print(f"{Fore.GREEN}Status: Active ✓")
        print(f"Name: {user_info['first_name']} {user_info['last_name'] or ''}")
        print(f"Username: @{user_info['username'] or 'No username'}")
        print(f"Phone: {user_info['phone'] or 'Not available'}")
        print(f"User ID: {user_info['id']}")
        print(f"Premium: {'Yes 👑' if user_info['is_premium'] else 'No'}")
    else:
        print(f"{Fore.RED}Status: {status.title()} ✗")
        if 'error' in session_info:
            print(f"Error: {session_info['error']}")


async def send_message(config, session_name, target, message, delay=0):
    """Send a message using a session with enhanced feedback"""
    print(f"{Fore.CYAN}📤 Sending message from '{session_name}' to '{target}'...")
    
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    try:
        result = await manager.send_message(session_name, target, message, delay=delay)
        
        if result['success']:
            print(f"{Fore.GREEN}✅ Message sent successfully!")
            print(f"  Target: {result.get('target_info', target)}")
            print(f"  Message ID: {result['message_id']}")
            print(f"  Length: {result['message_length']} characters")
            print(f"  Sent at: {result['date'][:19].replace('T', ' ')}")
        else:
            print(f"{Fore.RED}❌ Failed to send message: {result['error']}")
            if 'flood_wait_seconds' in result:
                print(f"{Fore.YELLOW}  ⏳ Please wait {result['flood_wait_seconds']} seconds before trying again")
    
    except Exception as e:
        print(f"{Fore.RED}❌ Unexpected error: {e}")


async def bulk_join_group(config, group_link, sessions_file=None, delay=5, no_randomize=False):
    """Join group with multiple sessions with progress tracking"""
    print(f"{Fore.CYAN}🚀 Preparing bulk group join...")
    
    # Get session names
    session_names = None
    if sessions_file:
        try:
            with open(sessions_file, 'r', encoding='utf-8') as f:
                session_names = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            print(f"📄 Loaded {len(session_names)} sessions from file")
        except FileNotFoundError:
            print(f"{Fore.RED}❌ Sessions file not found: {sessions_file}")
            return
        except Exception as e:
            print(f"{Fore.RED}❌ Error reading sessions file: {e}")
            return
    
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    try:
        result = await manager.bulk_join_group(group_link, session_names, delay, not no_randomize)
        
        if result['success']:
            success_rate = (result['successful'] / result['total_sessions']) * 100
            print(f"\n{Fore.GREEN}🎉 Bulk join completed!")
            print(f"📊 Results:")
            print(f"  Total sessions: {result['total_sessions']}")
            print(f"  ✅ Successful: {result['successful']}")
            print(f"  ❌ Failed: {result['failed']}")
            print(f"  📈 Success rate: {success_rate:.1f}%")
        else:
            print(f"{Fore.RED}❌ Bulk join failed")
    
    except Exception as e:
        print(f"{Fore.RED}❌ Unexpected error during bulk join: {e}")


def show_message_history(config, session_name, limit=10):
    """Show message sending history for a session"""
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    try:
        manager.print_message_history(session_name, limit)
    except Exception as e:
        print(f"{Fore.RED}❌ Error showing message history: {e}")


def show_stats(config):
    """Show performance statistics"""
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    stats = manager.get_stats()
    
    print(f"\n{Fore.CYAN}📊 Performance Statistics:")
    print(f"Total operations: {stats['operations']}")
    print(f"✅ Successful: {stats['successful']}")
    print(f"❌ Failed: {stats['failed']}")
    print(f"📈 Success rate: {stats['success_rate']:.1f}%")
    
    if stats['elapsed_time'] > 0:
        print(f"⏱️  Total time: {stats['elapsed_time']:.1f}s")


def cleanup_data(config, days=30):
    """Cleanup old data files"""
    manager = SessionManager(
        config['api_id'],
        config['api_hash'],
        config['sessions_folder']
    )
    
    print(f"{Fore.CYAN}🧹 Cleaning up data older than {days} days...")
    try:
        cleaned = manager.cleanup_old_data(days)
        if cleaned > 0:
            print(f"{Fore.GREEN}✅ Cleaned up {cleaned} old files")
        else:
            print(f"{Fore.YELLOW}💭 No old files found to clean")
    except Exception as e:
        print(f"{Fore.RED}❌ Error during cleanup: {e}")


def print_banner():
    """Print application banner with version info"""
    banner = f"""
{Fore.CYAN}╔═══════════════════════════════════════════╗
{Fore.CYAN}║     🚀 Telethon Session Manager v2.0     ║
{Fore.CYAN}║      Advanced Telegram Automation        ║
{Fore.CYAN}║          Optimized & Enhanced             ║
{Fore.CYAN}╚═══════════════════════════════════════════╝{Style.RESET_ALL}
    """
    print(banner)


def create_parser():
    """Create argument parser with all commands"""
    parser = argparse.ArgumentParser(
        description="🚀 Telethon Session Manager v2.0 - Advanced Telegram Automation",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Check command
    subparsers.add_parser('check', help='Check all sessions')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List all sessions')
    list_parser.add_argument('--detailed', '-d', action='store_true', 
                            help='Show detailed information')
    
    # Send command
    send_parser = subparsers.add_parser('send', help='Send a message')
    send_parser.add_argument('session', help='Session name')
    send_parser.add_argument('target', help='Username, phone, or user ID')
    send_parser.add_argument('message', help='Message to send')
    send_parser.add_argument('--delay', '-d', type=int, default=0, 
                            help='Delay in seconds before sending (default: 0)')
    
    # Bulk join command
    bulk_join_parser = subparsers.add_parser('bulk-join', help='Join group with multiple sessions')
    bulk_join_parser.add_argument('group_link', help='Group link (t.me/groupname or invite link)')
    bulk_join_parser.add_argument('--sessions-file', '-s', 
                                 help='File containing session names to use (one per line)')
    bulk_join_parser.add_argument('--delay', '-d', type=int, default=5, 
                                 help='Delay between joins in seconds (default: 5)')
    bulk_join_parser.add_argument('--no-randomize', action='store_true', 
                                 help='Disable random delay variation')
    
    # History command
    history_parser = subparsers.add_parser('history', help='Show message sending history')
    history_parser.add_argument('session', help='Session name')
    history_parser.add_argument('--limit', '-l', type=int, default=10, 
                               help='Number of history entries to show (default: 10)')
    
    # Stats command
    subparsers.add_parser('stats', help='Show performance statistics')
    
    # Cleanup command
    cleanup_parser = subparsers.add_parser('cleanup', help='Cleanup old data files')
    cleanup_parser.add_argument('--days', type=int, default=30,
                               help='Remove files older than N days (default: 30)')
    
    # Global options
    parser.add_argument('--verbose', '-v', action='store_true', 
                       help='Enable verbose logging')
    parser.add_argument('--quiet', '-q', action='store_true',
                       help='Suppress non-essential output')
    
    return parser


async def main_async():
    """Main async function with error handling"""
    global current_operation
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        print_banner()
        parser.print_help()
        return
    
    # Get configuration
    try:
        config = get_config()
    except SystemExit:
        return
    except Exception as e:
        print(f"{Fore.RED}❌ Configuration error: {e}")
        return
    
    # Setup logging
    setup_logging(config['log_level'], config['log_file'], args.verbose)
    
    if not args.quiet:
        print_banner()
    
    # Execute commands
    try:
        if args.command == 'check':
            current_operation = asyncio.create_task(check_sessions(config, args.verbose))
            await current_operation
        
        elif args.command == 'list':
            current_operation = asyncio.create_task(list_sessions(config, args.detailed))
            await current_operation
        
        elif args.command == 'send':
            current_operation = asyncio.create_task(send_message(config, args.session, args.target, args.message, args.delay))
            await current_operation
        
        elif args.command == 'bulk-join':
            current_operation = asyncio.create_task(bulk_join_group(config, args.group_link, args.sessions_file, args.delay, args.no_randomize))
            await current_operation
        
        elif args.command == 'history':
            show_message_history(config, args.session, args.limit)
        
        elif args.command == 'stats':
            show_stats(config)
        
        elif args.command == 'cleanup':
            cleanup_data(config, args.days)
    
    except asyncio.CancelledError:
        print(f"\n{Fore.YELLOW}⚠️  Operation cancelled by user")
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⚠️  Operation interrupted by user")
    except Exception as e:
        print(f"{Fore.RED}❌ Unexpected error: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
    
    finally:
        if shutdown_requested:
            print(f"{Fore.GREEN}✅ Shutdown completed successfully")


def main():
    """Main entry point"""
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⚠️  Program interrupted")
    except Exception as e:
        print(f"{Fore.RED}❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()