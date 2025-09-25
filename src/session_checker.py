import asyncio
import os
import logging
from typing import Dict, List, Tuple, Optional
from pathlib import Path
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, PhoneCodeInvalidError, AuthKeyUnregisteredError
from colorama import Fore, Style, init

# Initialize colorama for colored output
init(autoreset=True)

class SessionChecker:
    """
    Session checker class for validating Telethon sessions
    """
    
    def __init__(self, api_id: int, api_hash: str, sessions_folder: str = "./sessions"):
        self.api_id = api_id
        self.api_hash = api_hash
        self.sessions_folder = Path(sessions_folder)
        self.sessions_folder.mkdir(exist_ok=True)
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
    async def check_session(self, session_file: Path) -> Dict:
        """
        Check if a single session file is valid and working
        
        Args:
            session_file: Path to the session file
            
        Returns:
            Dict with session status information
        """
        session_name = session_file.stem
        client = None
        
        try:
            client = TelegramClient(str(session_file.with_suffix('')), self.api_id, self.api_hash)
            await client.connect()
            
            if not await client.is_user_authorized():
                return {
                    'session_name': session_name,
                    'status': 'unauthorized',
                    'error': 'Session is not authorized',
                    'user_info': None
                }
            
            # Get user information
            me = await client.get_me()
            
            return {
                'session_name': session_name,
                'status': 'active',
                'error': None,
                'user_info': {
                    'id': me.id,
                    'username': me.username,
                    'first_name': me.first_name,
                    'last_name': me.last_name,
                    'phone': me.phone,
                    'is_premium': getattr(me, 'premium', False)
                }
            }
            
        except AuthKeyUnregisteredError:
            return {
                'session_name': session_name,
                'status': 'invalid',
                'error': 'Auth key is unregistered or expired',
                'user_info': None
            }
            
        except Exception as e:
            self.logger.error(f"Error checking session {session_name}: {str(e)}")
            return {
                'session_name': session_name,
                'status': 'error',
                'error': str(e),
                'user_info': None
            }
            
        finally:
            if client and client.is_connected():
                await client.disconnect()
    
    async def check_all_sessions(self) -> List[Dict]:
        """
        Check all session files in the sessions folder
        
        Returns:
            List of dictionaries with session status information
        """
        session_files = list(self.sessions_folder.glob("*.session"))
        
        if not session_files:
            print(f"{Fore.YELLOW}No session files found in {self.sessions_folder}")
            return []
        
        print(f"{Fore.CYAN}Found {len(session_files)} session files")
        print(f"{Fore.CYAN}Checking sessions...")
        
        results = []
        
        for session_file in session_files:
            print(f"{Fore.BLUE}Checking {session_file.name}...")
            result = await self.check_session(session_file)
            results.append(result)
            
            # Print immediate feedback
            status = result['status']
            if status == 'active':
                user_info = result['user_info']
                username = user_info['username'] or 'No username'
                print(f"  {Fore.GREEN}✓ Active - {user_info['first_name']} (@{username})")
            elif status == 'unauthorized':
                print(f"  {Fore.YELLOW}⚠ Unauthorized")
            elif status == 'invalid':
                print(f"  {Fore.RED}✗ Invalid - {result['error']}")
            else:
                print(f"  {Fore.RED}✗ Error - {result['error']}")
        
        return results
    
    def print_summary(self, results: List[Dict]):
        """
        Print a summary of session check results
        
        Args:
            results: List of session check results
        """
        if not results:
            return
            
        active_sessions = [r for r in results if r['status'] == 'active']
        unauthorized_sessions = [r for r in results if r['status'] == 'unauthorized']
        invalid_sessions = [r for r in results if r['status'] == 'invalid']
        error_sessions = [r for r in results if r['status'] == 'error']
        
        print(f"\n{Fore.CYAN}═══ SESSION CHECK SUMMARY ═══")
        print(f"{Fore.GREEN}Active sessions: {len(active_sessions)}")
        print(f"{Fore.YELLOW}Unauthorized sessions: {len(unauthorized_sessions)}")
        print(f"{Fore.RED}Invalid sessions: {len(invalid_sessions)}")
        print(f"{Fore.RED}Error sessions: {len(error_sessions)}")
        print(f"{Fore.CYAN}Total sessions: {len(results)}")
        
        if active_sessions:
            print(f"\n{Fore.GREEN}Active Sessions:")
            for session in active_sessions:
                user_info = session['user_info']
                username = user_info['username'] or 'No username'
                premium_badge = " 👑" if user_info['is_premium'] else ""
                print(f"  • {session['session_name']} - {user_info['first_name']} (@{username}){premium_badge}")
        
        if unauthorized_sessions or invalid_sessions or error_sessions:
            print(f"\n{Fore.RED}Problem Sessions:")
            for session in unauthorized_sessions + invalid_sessions + error_sessions:
                print(f"  • {session['session_name']} - {session['status']}: {session['error']}")

async def main():
    """
    Main function for testing the session checker
    """
    # This is just for testing - normally API credentials come from environment
    API_ID = 123456  # Replace with your API ID
    API_HASH = "your_api_hash"  # Replace with your API hash
    
    checker = SessionChecker(API_ID, API_HASH)
    results = await checker.check_all_sessions()
    checker.print_summary(results)

if __name__ == "__main__":
    asyncio.run(main())