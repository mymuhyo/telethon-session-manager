import asyncio
import os
import logging
from typing import Dict, List, Optional, Union
from pathlib import Path
from telethon import TelegramClient
from telethon.errors import (
    SessionPasswordNeededError, PhoneCodeInvalidError, 
    AuthKeyUnregisteredError, UsernameNotOccupiedError,
    UsernameInvalidError, FloodWaitError
)
from telethon.tl.functions.account import UpdateUsernameRequest, UpdateProfileRequest
from telethon.tl.functions.messages import GetDialogsRequest
from telethon.tl.types import InputPeerEmpty
from colorama import Fore, Style, init
from .session_checker import SessionChecker

# Initialize colorama for colored output
init(autoreset=True)

class SessionManager:
    """
    Advanced session manager for Telethon sessions with management capabilities
    """
    
    def __init__(self, api_id: int, api_hash: str, sessions_folder: str = "./sessions"):
        self.api_id = api_id
        self.api_hash = api_hash
        self.sessions_folder = Path(sessions_folder)
        self.sessions_folder.mkdir(exist_ok=True)
        
        # Initialize session checker
        self.checker = SessionChecker(api_id, api_hash, sessions_folder)
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
    async def change_username(self, session_name: str, new_username: str) -> Dict:
        """
        Change username for a specific session
        
        Args:
            session_name: Name of the session file (without .session extension)
            new_username: New username to set (without @)
            
        Returns:
            Dict with operation result
        """
        client = None
        
        try:
            session_path = self.sessions_folder / session_name
            client = TelegramClient(str(session_path), self.api_id, self.api_hash)
            await client.connect()
            
            if not await client.is_user_authorized():
                return {
                    'success': False,
                    'error': 'Session is not authorized',
                    'old_username': None,
                    'new_username': None
                }
            
            # Get current user info
            me = await client.get_me()
            old_username = me.username
            
            # Remove @ if present
            clean_username = new_username.lstrip('@')
            
            # Update username
            await client(UpdateUsernameRequest(username=clean_username))
            
            return {
                'success': True,
                'error': None,
                'old_username': old_username,
                'new_username': clean_username,
                'session_name': session_name
            }
            
        except UsernameNotOccupiedError:
            return {
                'success': False,
                'error': 'Username is already taken',
                'old_username': None,
                'new_username': new_username
            }
            
        except UsernameInvalidError:
            return {
                'success': False,
                'error': 'Username is invalid',
                'old_username': None,
                'new_username': new_username
            }
            
        except FloodWaitError as e:
            return {
                'success': False,
                'error': f'Rate limited. Wait {e.seconds} seconds',
                'old_username': None,
                'new_username': new_username
            }
            
        except Exception as e:
            self.logger.error(f"Error changing username for {session_name}: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'old_username': None,
                'new_username': new_username
            }
            
        finally:
            if client and client.is_connected():
                await client.disconnect()
    
    async def update_profile(self, session_name: str, first_name: str = None, 
                           last_name: str = None, about: str = None) -> Dict:
        """
        Update profile information for a session
        
        Args:
            session_name: Name of the session file (without .session extension)
            first_name: New first name (optional)
            last_name: New last name (optional)
            about: New bio/about text (optional)
            
        Returns:
            Dict with operation result
        """
        client = None
        
        try:
            session_path = self.sessions_folder / session_name
            client = TelegramClient(str(session_path), self.api_id, self.api_hash)
            await client.connect()
            
            if not await client.is_user_authorized():
                return {
                    'success': False,
                    'error': 'Session is not authorized'
                }
            
            # Get current user info
            me = await client.get_me()
            
            # Use current values if new ones not provided
            new_first_name = first_name if first_name is not None else me.first_name
            new_last_name = last_name if last_name is not None else me.last_name
            new_about = about if about is not None else getattr(me, 'about', '')
            
            # Update profile
            await client(UpdateProfileRequest(
                first_name=new_first_name,
                last_name=new_last_name,
                about=new_about
            ))
            
            return {
                'success': True,
                'error': None,
                'session_name': session_name,
                'old_profile': {
                    'first_name': me.first_name,
                    'last_name': me.last_name,
                    'about': getattr(me, 'about', '')
                },
                'new_profile': {
                    'first_name': new_first_name,
                    'last_name': new_last_name,
                    'about': new_about
                }
            }
            
        except FloodWaitError as e:
            return {
                'success': False,
                'error': f'Rate limited. Wait {e.seconds} seconds'
            }
            
        except Exception as e:
            self.logger.error(f"Error updating profile for {session_name}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
            
        finally:
            if client and client.is_connected():
                await client.disconnect()
    
    async def get_recent_messages(self, session_name: str, limit: int = 10) -> Dict:
        """
        Get recent messages from all chats for a session
        
        Args:
            session_name: Name of the session file (without .session extension)
            limit: Number of recent messages to retrieve
            
        Returns:
            Dict with messages information
        """
        client = None
        
        try:
            session_path = self.sessions_folder / session_name
            client = TelegramClient(str(session_path), self.api_id, self.api_hash)
            await client.connect()
            
            if not await client.is_user_authorized():
                return {
                    'success': False,
                    'error': 'Session is not authorized',
                    'messages': []
                }
            
            # Get dialogs (chats)
            dialogs = await client.get_dialogs(limit=20)
            
            messages_info = []
            message_count = 0
            
            for dialog in dialogs:
                if message_count >= limit:
                    break
                    
                # Get recent messages from this chat
                chat_messages = await client.get_messages(dialog, limit=min(5, limit - message_count))
                
                for message in chat_messages:
                    if message_count >= limit:
                        break
                        
                    if message.text:  # Only text messages
                        messages_info.append({
                            'chat_title': dialog.title,
                            'chat_id': dialog.id,
                            'message_id': message.id,
                            'text': message.text[:100] + '...' if len(message.text) > 100 else message.text,
                            'date': message.date.isoformat(),
                            'sender_id': message.sender_id,
                            'is_outgoing': message.out
                        })
                        message_count += 1
            
            return {
                'success': True,
                'error': None,
                'session_name': session_name,
                'messages': messages_info,
                'total_chats': len(dialogs)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting messages for {session_name}: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'messages': []
            }
            
        finally:
            if client and client.is_connected():
                await client.disconnect()
    
    async def send_message(self, session_name: str, target: Union[str, int], message: str) -> Dict:
        """
        Send a message using a session
        
        Args:
            session_name: Name of the session file (without .session extension)
            target: Username, phone number, or user ID to send message to
            message: Message text to send
            
        Returns:
            Dict with operation result
        """
        client = None
        
        try:
            session_path = self.sessions_folder / session_name
            client = TelegramClient(str(session_path), self.api_id, self.api_hash)
            await client.connect()
            
            if not await client.is_user_authorized():
                return {
                    'success': False,
                    'error': 'Session is not authorized'
                }
            
            # Send message
            sent_message = await client.send_message(target, message)
            
            return {
                'success': True,
                'error': None,
                'session_name': session_name,
                'target': target,
                'message_id': sent_message.id,
                'date': sent_message.date.isoformat()
            }
            
        except FloodWaitError as e:
            return {
                'success': False,
                'error': f'Rate limited. Wait {e.seconds} seconds'
            }
            
        except Exception as e:
            self.logger.error(f"Error sending message from {session_name}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
            
        finally:
            if client and client.is_connected():
                await client.disconnect()
    
    async def list_sessions_with_details(self) -> List[Dict]:
        """
        Get detailed information about all sessions
        
        Returns:
            List of dictionaries with detailed session information
        """
        results = await self.checker.check_all_sessions()
        return results
    
    def print_session_details(self, session_info: Dict):
        """
        Print detailed information about a session
        
        Args:
            session_info: Session information dictionary
        """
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
            print(f"{Fore.RED}Status: {status.title()}")
            print(f"Error: {session_info['error']}")

async def main():
    """
    Main function for testing the session manager
    """
    # This is just for testing - normally API credentials come from environment
    API_ID = 123456  # Replace with your API ID
    API_HASH = "your_api_hash"  # Replace with your API hash
    
    manager = SessionManager(API_ID, API_HASH)
    sessions = await manager.list_sessions_with_details()
    
    for session in sessions:
        manager.print_session_details(session)

if __name__ == "__main__":
    asyncio.run(main())