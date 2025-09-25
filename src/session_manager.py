#!/usr/bin/env python3
"""
Optimized Telethon Session Manager
Advanced session management with bulk operations and group management
"""

import asyncio
import os
import logging
import json
import time
import random
import csv
from datetime import datetime
from typing import Dict, List, Optional, Union, Tuple, Any
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from telethon import TelegramClient
from telethon.errors import (
    SessionPasswordNeededError, PhoneCodeInvalidError, 
    AuthKeyUnregisteredError, UsernameNotOccupiedError,
    UsernameInvalidError, FloodWaitError, PeerFloodError,
    UserPrivacyRestrictedError, ChatWriteForbiddenError,
    ChannelPrivateError, InviteHashExpiredError, UserAlreadyParticipantError,
    ChatAdminRequiredError, UserBannedInChannelError
)
from telethon.tl.functions.account import UpdateUsernameRequest, UpdateProfileRequest
from telethon.tl.functions.messages import GetDialogsRequest, ImportChatInviteRequest
from telethon.tl.functions.channels import JoinChannelRequest, GetParticipantsRequest
from telethon.tl.types import InputPeerEmpty, ChannelParticipantsSearch
from colorama import Fore, Style, init
from .session_checker import SessionChecker

# Initialize colorama for colored output
init(autoreset=True)


class SessionManager:
    """
    Advanced session manager for Telethon sessions with management capabilities
    Optimized for performance and reliability
    """
    
    def __init__(self, api_id: int, api_hash: str, sessions_folder: str = "./sessions", 
                 max_concurrent: int = 5):
        self.api_id = api_id
        self.api_hash = api_hash
        self.sessions_folder = Path(sessions_folder)
        self.sessions_folder.mkdir(exist_ok=True)
        self.max_concurrent = max_concurrent
        
        # Initialize session checker
        self.checker = SessionChecker(api_id, api_hash, sessions_folder)
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        
        # Create folders for data storage
        self._create_data_folders()
        
        # Load configurations
        self._load_message_templates()
        
        # Performance tracking
        self.stats = {
            'operations': 0,
            'successful': 0,
            'failed': 0,
            'start_time': None
        }
    
    def _create_data_folders(self):
        """Create necessary data folders"""
        folders = ['message_history', 'exports', 'logs', 'temp']
        for folder in folders:
            (self.sessions_folder / folder).mkdir(exist_ok=True)
    
    def _load_message_templates(self):
        """Load message templates with support for custom templates"""
        templates_file = self.sessions_folder / 'templates.json'
        
        default_templates = {
            'greeting': [
                "Salom! Qalaysizlar?",
                "Assalom alaykum! Ishlar qalaydi?",
                "Salom, do'stim! Ahvollar qanday?",
                "Yaxshimisizlar? Qanday o'tasizlar?"
            ],
            'business': [
                "Biznes taklifim bor, muhokama qilsak bo'ladimi?",
                "Yangi loyiha haqida gaplashmoqchimaniz",
                "Hamkorlik masalasida suhbatlashsak?",
                "Foydali taklif bilan keldim, qiziqasizmi?"
            ],
            'follow_up': [
                "Avvalgi xabarimga javob berasizmi?",
                "O'sha masala haqida fikringiz qanday?",
                "Kutganimdek javob kelmadi, qanday o'ylaysiz?",
                "Taklifim haqida o'ylab ko'rdingizmi?"
            ],
            'marketing': [
                "Yangi mahsulot chiqdi! Ko'rib chiqasizmi?",
                "Maxsus taklif - faqat sizga!",
                "Chegirmalar boshlanadi, bilasizmi?",
                "Premium xizmatimiz bilan tanishib chiqing!"
            ]
        }
        
        try:
            if templates_file.exists():
                with open(templates_file, 'r', encoding='utf-8') as f:
                    custom_templates = json.load(f)
                # Merge custom templates with defaults
                for key, value in custom_templates.items():
                    if key in default_templates:
                        default_templates[key].extend(value)
                    else:
                        default_templates[key] = value
        except Exception as e:
            self.logger.warning(f"Could not load custom templates: {e}")
        
        self.message_templates = default_templates
    
    def _start_operation(self):
        """Start performance tracking"""
        self.stats['start_time'] = time.time()
        self.stats['operations'] += 1
    
    def _end_operation(self, success: bool = True):
        """End performance tracking"""
        if success:
            self.stats['successful'] += 1
        else:
            self.stats['failed'] += 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        elapsed = time.time() - (self.stats['start_time'] or time.time())
        return {
            **self.stats,
            'elapsed_time': elapsed,
            'success_rate': (self.stats['successful'] / max(1, self.stats['operations'])) * 100
        }
    
    async def _create_client(self, session_name: str) -> TelegramClient:
        """Create and connect Telegram client with error handling"""
        session_path = self.sessions_folder / session_name
        client = TelegramClient(str(session_path), self.api_id, self.api_hash)
        
        try:
            await client.connect()
            if not await client.is_user_authorized():
                await client.disconnect()
                raise AuthKeyUnregisteredError("Session is not authorized")
            return client
        except Exception as e:
            if client.is_connected():
                await client.disconnect()
            raise e
    
    def _save_message_history(self, session_name: str, target: str, message: str, 
                             message_id: int = None, success: bool = True, error: str = None):
        """Save message history to file with optimization"""
        history_file = self.sessions_folder / 'message_history' / f"{session_name}_history.json"
        
        history_entry = {
            'timestamp': datetime.now().isoformat(),
            'target': str(target),
            'message': message[:200] + '...' if len(message) > 200 else message,  # Truncate long messages
            'message_id': message_id,
            'success': success,
            'error': error
        }
        
        try:
            history = []
            if history_file.exists() and history_file.stat().st_size > 0:
                with open(history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            
            history.append(history_entry)
            
            # Keep only last 500 messages for performance
            if len(history) > 500:
                history = history[-500:]
            
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, ensure_ascii=False, indent=None)  # Compact JSON
        except Exception as e:
            self.logger.error(f"Failed to save message history: {e}")
    
    def get_random_template(self, template_type: str = 'greeting') -> str:
        """Get random message template with fallback"""
        templates = self.message_templates.get(template_type, self.message_templates['greeting'])
        return random.choice(templates)
    
    def _detect_target_type(self, target: str) -> str:
        """Detect target type (username, phone, user_id) with validation"""
        target_str = str(target).strip()
        if target_str.startswith('@'):
            return 'username'
        elif target_str.startswith('+') or (target_str.isdigit() and len(target_str) > 10):
            return 'phone'
        elif target_str.isdigit():
            return 'user_id'
        elif target_str.startswith('-'):
            return 'group_id'
        else:
            return 'username'  # Default to username
    
    # ========== CORE SESSION MANAGEMENT ==========
    
    async def change_username(self, session_name: str, new_username: str) -> Dict[str, Any]:
        """Change username for a specific session with enhanced error handling"""
        self._start_operation()
        client = None
        
        try:
            client = await self._create_client(session_name)
            
            # Get current user info
            me = await client.get_me()
            old_username = me.username
            
            # Clean username
            clean_username = new_username.lstrip('@').lower()
            
            # Validate username
            if not clean_username.isalnum() and '_' not in clean_username:
                raise UsernameInvalidError("Username must contain only letters, numbers, and underscores")
            
            # Update username
            await client(UpdateUsernameRequest(username=clean_username))
            
            result = {
                'success': True,
                'error': None,
                'old_username': old_username,
                'new_username': clean_username,
                'session_name': session_name
            }
            self._end_operation(True)
            return result
            
        except (UsernameNotOccupiedError, UsernameInvalidError) as e:
            result = {
                'success': False,
                'error': str(e),
                'old_username': None,
                'new_username': new_username
            }
            self._end_operation(False)
            return result
            
        except FloodWaitError as e:
            result = {
                'success': False,
                'error': f'Rate limited. Wait {e.seconds} seconds',
                'flood_wait_seconds': e.seconds
            }
            self._end_operation(False)
            return result
            
        except Exception as e:
            self.logger.error(f"Error changing username for {session_name}: {str(e)}")
            result = {
                'success': False,
                'error': str(e),
                'old_username': None,
                'new_username': new_username
            }
            self._end_operation(False)
            return result
            
        finally:
            if client and client.is_connected():
                await client.disconnect()
    
    async def update_profile(self, session_name: str, first_name: str = None, 
                           last_name: str = None, about: str = None) -> Dict[str, Any]:
        """Update profile information for a session with validation"""
        self._start_operation()
        client = None
        
        try:
            client = await self._create_client(session_name)
            
            # Get current user info
            me = await client.get_me()
            
            # Validate input lengths
            if first_name and len(first_name) > 64:
                first_name = first_name[:64]
            if last_name and len(last_name) > 64:
                last_name = last_name[:64]
            if about and len(about) > 70:
                about = about[:70]
            
            # Use current values if new ones not provided
            new_first_name = first_name if first_name is not None else me.first_name
            new_last_name = last_name if last_name is not None else me.last_name
            new_about = about if about is not None else getattr(me, 'about', '')
            
            # Update profile
            await client(UpdateProfileRequest(
                first_name=new_first_name or '',
                last_name=new_last_name or '',
                about=new_about or ''
            ))
            
            result = {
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
            self._end_operation(True)
            return result
            
        except FloodWaitError as e:
            result = {
                'success': False,
                'error': f'Rate limited. Wait {e.seconds} seconds',
                'flood_wait_seconds': e.seconds
            }
            self._end_operation(False)
            return result
            
        except Exception as e:
            self.logger.error(f"Error updating profile for {session_name}: {str(e)}")
            result = {
                'success': False,
                'error': str(e)
            }
            self._end_operation(False)
            return result
            
        finally:
            if client and client.is_connected():
                await client.disconnect()
    
    # ========== MESSAGING OPERATIONS ==========
    
    async def send_message(self, session_name: str, target: Union[str, int], 
                          message: str, delay: int = 0) -> Dict[str, Any]:
        """Send message with enhanced features and error handling"""
        self._start_operation()
        client = None
        
        # Add delay if specified
        if delay > 0:
            await asyncio.sleep(delay)
        
        try:
            client = await self._create_client(session_name)
            
            # Get target info for better logging
            try:
                target_entity = await client.get_entity(target)
                target_info = getattr(target_entity, 'title', None) or \
                             f"{getattr(target_entity, 'first_name', '')} {getattr(target_entity, 'last_name', '')}".strip() or \
                             str(target)
            except:
                target_info = str(target)
            
            # Send message with retry logic
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    sent_message = await client.send_message(target, message)
                    break
                except FloodWaitError as e:
                    if attempt == max_retries - 1:
                        raise e
                    await asyncio.sleep(min(e.seconds, 60))  # Cap wait time at 60 seconds
            
            result = {
                'success': True,
                'error': None,
                'session_name': session_name,
                'target': str(target),
                'target_info': target_info,
                'message_id': sent_message.id,
                'date': sent_message.date.isoformat(),
                'message_length': len(message)
            }
            
            # Save to history
            self._save_message_history(session_name, target, message, 
                                     sent_message.id, success=True)
            
            self._end_operation(True)
            return result
            
        except FloodWaitError as e:
            error_msg = f'Rate limited. Wait {e.seconds} seconds'
            self._save_message_history(session_name, target, message, 
                                     success=False, error=error_msg)
            result = {
                'success': False,
                'error': error_msg,
                'flood_wait_seconds': e.seconds
            }
            self._end_operation(False)
            return result
        
        except (PeerFloodError, UserPrivacyRestrictedError, ChatWriteForbiddenError) as e:
            error_msg = str(e)
            self._save_message_history(session_name, target, message, 
                                     success=False, error=error_msg)
            result = {
                'success': False,
                'error': error_msg
            }
            self._end_operation(False)
            return result
            
        except Exception as e:
            error_msg = str(e)
            self.logger.error(f"Error sending message from {session_name}: {error_msg}")
            self._save_message_history(session_name, target, message, 
                                     success=False, error=error_msg)
            result = {
                'success': False,
                'error': error_msg
            }
            self._end_operation(False)
            return result
            
        finally:
            if client and client.is_connected():
                await client.disconnect()
    
    # ========== BULK OPERATIONS (OPTIMIZED) ==========
    
    async def send_batch_messages(self, session_names: List[str], targets: List[Union[str, int]], 
                                 message: str, delay_between: int = 1, 
                                 randomize_delay: bool = True, max_concurrent: int = None) -> Dict[str, Any]:
        """Send message to multiple targets with concurrent processing"""
        max_concurrent = max_concurrent or self.max_concurrent
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def send_single(session_name: str, target: Union[str, int]):
            async with semaphore:
                current_delay = delay_between
                if randomize_delay and delay_between > 0:
                    variation = max(1, delay_between // 2)
                    current_delay += random.randint(0, variation)
                
                result = await self.send_message(session_name, target, message, current_delay)
                return result
        
        # Create tasks for all combinations
        tasks = []
        for session_name in session_names:
            for target in targets:
                task = send_single(session_name, target)
                tasks.append(task)
        
        # Execute with progress tracking
        results = []
        successful = 0
        failed = 0
        
        print(f"{Fore.CYAN}📤 Starting bulk message sending...")
        print(f"Sessions: {len(session_names)}")
        print(f"Targets: {len(targets)}")
        print(f"Total operations: {len(tasks)}\n")
        
        # Process in batches to avoid overwhelming
        batch_size = max_concurrent * 2
        for i in range(0, len(tasks), batch_size):
            batch = tasks[i:i + batch_size]
            batch_results = await asyncio.gather(*batch, return_exceptions=True)
            
            for result in batch_results:
                if isinstance(result, Exception):
                    failed += 1
                    results.append({'success': False, 'error': str(result)})
                else:
                    results.append(result)
                    if result.get('success'):
                        successful += 1
                    else:
                        failed += 1
            
            # Progress update
            completed = i + len(batch)
            progress = (completed / len(tasks)) * 100
            print(f"{Fore.YELLOW}Progress: {completed}/{len(tasks)} ({progress:.1f}%)")
        
        return {
            'success': True,
            'total_operations': len(tasks),
            'successful': successful,
            'failed': failed,
            'results': results
        }
    
    async def bulk_join_group(self, group_link: str, session_names: List[str] = None, 
                             delay_between: int = 5, randomize_delay: bool = True) -> Dict[str, Any]:
        """Join group with multiple sessions - optimized"""
        if session_names is None:
            sessions = await self.list_sessions_with_details()
            session_names = [s['session_name'] for s in sessions if s['status'] == 'active']
        
        results = []
        successful = 0
        failed = 0
        
        print(f"{Fore.CYAN}🚀 Starting bulk group join...")
        print(f"Group: {group_link}")
        print(f"Sessions: {len(session_names)}")
        print(f"Delay: {delay_between}s (+random variation: {randomize_delay})\n")
        
        for i, session_name in enumerate(session_names, 1):
            print(f"{Fore.YELLOW}[{i}/{len(session_names)}] {session_name} joining...")
            
            # Smart delay calculation
            if i > 1:
                current_delay = delay_between
                if randomize_delay and delay_between > 0:
                    variation = max(1, delay_between // 2)
                    current_delay += random.randint(0, variation)
                await asyncio.sleep(current_delay)
            
            result = await self.join_group(session_name, group_link)
            results.append(result)
            
            if result['success']:
                successful += 1
                if 'message' in result:
                    print(f"{Fore.BLUE}  ℹ {result['message']}")
                else:
                    group_name = result.get('group_title', 'Group')
                    print(f"{Fore.GREEN}  ✓ Successfully joined: {group_name}")
            else:
                failed += 1
                print(f"{Fore.RED}  ✗ Failed: {result['error']}")
                
                # Intelligent retry logic
                if 'flood_wait_seconds' in result:
                    wait_time = min(result['flood_wait_seconds'], 300)  # Cap at 5 minutes
                    print(f"{Fore.YELLOW}  ⏳ Waiting {wait_time}s due to rate limit...")
                    await asyncio.sleep(wait_time)
            
            print()
        
        print(f"{Fore.CYAN}📊 Bulk join completed!")
        print(f"{Fore.GREEN}✓ Successful: {successful}")
        print(f"{Fore.RED}✗ Failed: {failed}")
        
        return {
            'success': True,
            'total_sessions': len(session_names),
            'successful': successful,
            'failed': failed,
            'results': results
        }
    
    async def join_group(self, session_name: str, group_link: str) -> Dict[str, Any]:
        """Join a group or channel using session - optimized"""
        self._start_operation()
        client = None
        
        try:
            client = await self._create_client(session_name)
            
            # Parse group link intelligently
            if 't.me/' in group_link:
                if '+' in group_link:  # Invite link
                    hash_part = group_link.split('+')[-1].split('?')[0]  # Remove query params
                    result = await client(ImportChatInviteRequest(hash_part))
                    chat = result.chats[0] if result.chats else result.chat
                else:  # Public group/channel
                    username = group_link.split('/')[-1].split('?')[0]  # Remove query params
                    entity = await client.get_entity(username)
                    await client(JoinChannelRequest(entity))
                    chat = entity
            else:
                # Direct username or ID
                entity = await client.get_entity(group_link)
                await client(JoinChannelRequest(entity))
                chat = entity
            
            result = {
                'success': True,
                'error': None,
                'session_name': session_name,
                'group_title': chat.title,
                'group_id': chat.id,
                'group_username': getattr(chat, 'username', None)
            }
            self._end_operation(True)
            return result
            
        except UserAlreadyParticipantError:
            result = {
                'success': True,
                'error': None,
                'session_name': session_name,
                'message': 'Already a member of this group'
            }
            self._end_operation(True)
            return result
        
        except (InviteHashExpiredError, ChannelPrivateError, UserBannedInChannelError) as e:
            result = {
                'success': False,
                'error': str(e)
            }
            self._end_operation(False)
            return result
        
        except FloodWaitError as e:
            result = {
                'success': False,
                'error': f'Rate limited. Wait {e.seconds} seconds',
                'flood_wait_seconds': e.seconds
            }
            self._end_operation(False)
            return result
        
        except Exception as e:
            self.logger.error(f"Error joining group from {session_name}: {str(e)}")
            result = {
                'success': False,
                'error': str(e)
            }
            self._end_operation(False)
            return result
        
        finally:
            if client and client.is_connected():
                await client.disconnect()
    
    # ========== UTILITY METHODS ==========
    
    async def list_sessions_with_details(self) -> List[Dict[str, Any]]:
        """Get detailed information about all sessions"""
        results = await self.checker.check_all_sessions()
        return results
    
    def get_message_history(self, session_name: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get message sending history for a session - optimized"""
        history_file = self.sessions_folder / 'message_history' / f"{session_name}_history.json"
        
        if not history_file.exists():
            return []
        
        try:
            with open(history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
            return history[-limit:] if len(history) > limit else history
        except Exception as e:
            self.logger.error(f"Failed to read message history: {e}")
            return []
    
    def print_message_history(self, session_name: str, limit: int = 10):
        """Print formatted message history with better formatting"""
        history = self.get_message_history(session_name, limit)
        
        if not history:
            print(f"{Fore.YELLOW}No message history found for {session_name}")
            return
        
        print(f"\n{Fore.CYAN}═══ MESSAGE HISTORY - {session_name.upper()} ═══")
        print(f"Showing last {len(history)} messages:\n")
        
        for i, entry in enumerate(reversed(history), 1):
            timestamp = datetime.fromisoformat(entry['timestamp']).strftime("%m-%d %H:%M:%S")
            status_icon = "✓" if entry['success'] else "✗"
            status_color = Fore.GREEN if entry['success'] else Fore.RED
            
            print(f"{status_color}{i:2}. {status_icon} {timestamp} → {entry['target']}")
            print(f"    {entry['message'][:80]}{'...' if len(entry['message']) > 80 else ''}")
            
            if not entry['success'] and entry.get('error'):
                print(f"    {Fore.RED}Error: {entry['error'][:60]}")
            elif entry.get('message_id'):
                print(f"    {Fore.BLUE}ID: {entry['message_id']}")
            
            if i < len(history):
                print()
    
    def cleanup_old_data(self, days_old: int = 30):
        """Cleanup old data files for performance"""
        cutoff_time = time.time() - (days_old * 24 * 60 * 60)
        cleanup_count = 0
        
        # Cleanup old history files
        history_dir = self.sessions_folder / 'message_history'
        if history_dir.exists():
            for history_file in history_dir.glob('*.json'):
                if history_file.stat().st_mtime < cutoff_time:
                    history_file.unlink()
                    cleanup_count += 1
        
        # Cleanup temp files
        temp_dir = self.sessions_folder / 'temp'
        if temp_dir.exists():
            for temp_file in temp_dir.glob('*'):
                if temp_file.stat().st_mtime < cutoff_time:
                    temp_file.unlink()
                    cleanup_count += 1
        
        if cleanup_count > 0:
            self.logger.info(f"Cleaned up {cleanup_count} old files")
        
        return cleanup_count
    
    def export_stats(self, filename: str = None) -> str:
        """Export performance statistics to JSON"""
        if not filename:
            filename = f"stats_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        stats_file = self.sessions_folder / 'exports' / filename
        stats_data = {
            'timestamp': datetime.now().isoformat(),
            'stats': self.get_stats(),
            'session_count': len(list(self.sessions_folder.glob('*.session'))),
            'templates': list(self.message_templates.keys())
        }
        
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(stats_data, f, ensure_ascii=False, indent=2)
        
        return str(stats_file)


# ========== HELPER FUNCTIONS ==========

def validate_session_name(session_name: str) -> bool:
    """Validate session name format"""
    return bool(session_name and session_name.replace('_', '').replace('-', '').isalnum())


def format_duration(seconds: float) -> str:
    """Format duration in human readable format"""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        return f"{seconds/60:.1f}m"
    else:
        return f"{seconds/3600:.1f}h"
