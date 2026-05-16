#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
APIPulse - Lightweight Terminal HTTP API Testing & Debugging Engine
轻量级终端HTTP API测试与调试引擎

A zero-dependency, pure Python CLI tool for HTTP API testing, debugging,
and automation. Features request history, environment management, batch testing,
and response comparison.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.request
import urllib.parse
import urllib.error
import ssl
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path

__version__ = "1.0.0"
__author__ = "APIPulse Team"

# ANSI Color Codes
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"

class Config:
    """Configuration management"""
    CONFIG_DIR = Path.home() / ".apipulse"
    HISTORY_FILE = CONFIG_DIR / "history.json"
    ENV_FILE = CONFIG_DIR / "environments.json"
    COLLECTIONS_DIR = CONFIG_DIR / "collections"
    
    @classmethod
    def init(cls):
        """Initialize configuration directory"""
        cls.CONFIG_DIR.mkdir(exist_ok=True)
        cls.COLLECTIONS_DIR.mkdir(exist_ok=True)
        if not cls.HISTORY_FILE.exists():
            cls.save_json(cls.HISTORY_FILE, [])
        if not cls.ENV_FILE.exists():
            cls.save_json(cls.ENV_FILE, {"default": {}})
    
    @classmethod
    def load_json(cls, filepath: Path) -> Any:
        """Load JSON file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return None
    
    @classmethod
    def save_json(cls, filepath: Path, data: Any):
        """Save JSON file"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

class HTTPClient:
    """HTTP Client for making requests"""
    
    def __init__(self, timeout: int = 30, verify_ssl: bool = True):
        self.timeout = timeout
        self.verify_ssl = verify_ssl
    
    def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        data: Optional[str] = None,
        params: Optional[Dict[str, str]] = None
    ) -> Tuple[int, Dict[str, str], str, float]:
        """
        Make HTTP request
        
        Returns:
            Tuple of (status_code, headers, body, duration_ms)
        """
        start_time = time.time()
        
        # Add query parameters
        if params:
            parsed = urllib.parse.urlparse(url)
            query = urllib.parse.parse_qs(parsed.query)
            query.update(params)
            new_query = urllib.parse.urlencode(query, doseq=True)
            url = urllib.parse.urlunparse(parsed._replace(query=new_query))
        
        # Prepare request
        req = urllib.request.Request(url, method=method.upper())
        
        # Add headers
        default_headers = {
            'User-Agent': f'APIPulse/{__version__}',
            'Accept': '*/*',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive'
        }
        
        if headers:
            default_headers.update(headers)
        
        for key, value in default_headers.items():
            req.add_header(key, value)
        
        # Add body
        if data:
            if isinstance(data, str):
                data = data.encode('utf-8')
            req.data = data
        
        # Create SSL context
        ssl_context = ssl.create_default_context()
        if not self.verify_ssl:
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
        
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=ssl_context) as response:
                duration = (time.time() - start_time) * 1000
                status_code = response.getcode()
                headers = dict(response.headers)
                
                # Read body
                body = response.read()
                try:
                    body = body.decode('utf-8')
                except UnicodeDecodeError:
                    body = body.decode('utf-8', errors='replace')
                
                return status_code, headers, body, duration
                
        except urllib.error.HTTPError as e:
            duration = (time.time() - start_time) * 1000
            body = e.read()
            try:
                body = body.decode('utf-8')
            except UnicodeDecodeError:
                body = body.decode('utf-8', errors='replace')
            return e.code, dict(e.headers), body, duration
        
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            raise Exception(f"Request failed: {str(e)}")

class Formatter:
    """Output formatting utilities"""
    
    @staticmethod
    def colorize(text: str, color: str) -> str:
        """Apply color to text"""
        return f"{color}{text}{Colors.RESET}"
    
    @staticmethod
    def format_json(data: str) -> str:
        """Format and colorize JSON"""
        try:
            parsed = json.loads(data)
            formatted = json.dumps(parsed, indent=2, ensure_ascii=False)
            return Formatter.syntax_highlight_json(formatted)
        except json.JSONDecodeError:
            return data
    
    @staticmethod
    def syntax_highlight_json(text: str) -> str:
        """Simple JSON syntax highlighting"""
        # Keywords
        text = re.sub(r'"(true|false|null)"', f'{Colors.MAGENTA}\\1{Colors.RESET}', text)
        # Strings
        text = re.sub(r'"([^"]*)"', f'{Colors.GREEN}"\\1"{Colors.RESET}', text)
        # Numbers
        text = re.sub(r':\s*(-?\d+\.?\d*)', f': {Colors.YELLOW}\\1{Colors.RESET}', text)
        # Keys
        text = re.sub(r'({|,\s*)"([^"]+)":', f'\\1{Colors.CYAN}"\\2"{Colors.RESET}:', text)
        return text
    
    @staticmethod
    def format_headers(headers: Dict[str, str]) -> str:
        """Format HTTP headers"""
        lines = []
        for key, value in headers.items():
            lines.append(f"{Colors.CYAN}{key}{Colors.RESET}: {value}")
        return "\n".join(lines)
    
    @staticmethod
    def status_color(code: int) -> str:
        """Get color for status code"""
        if 200 <= code < 300:
            return Colors.GREEN
        elif 300 <= code < 400:
            return Colors.YELLOW
        elif 400 <= code < 500:
            return Colors.MAGENTA
        else:
            return Colors.RED
    
    @staticmethod
    def format_status(code: int) -> str:
        """Format status code with color"""
        color = Formatter.status_color(code)
        return f"{color}{code}{Colors.RESET}"
    
    @staticmethod
    def truncate(text: str, max_length: int = 1000) -> str:
        """Truncate text if too long"""
        if len(text) > max_length:
            return text[:max_length] + f"\n{Colors.DIM}... ({len(text) - max_length} more characters){Colors.RESET}"
        return text

class HistoryManager:
    """Manage request history"""
    
    @staticmethod
    def add(entry: Dict[str, Any]):
        """Add entry to history"""
        history = Config.load_json(Config.HISTORY_FILE) or []
        entry['timestamp'] = datetime.now().isoformat()
        entry['id'] = len(history) + 1
        history.append(entry)
        # Keep last 1000 entries
        if len(history) > 1000:
            history = history[-1000:]
        Config.save_json(Config.HISTORY_FILE, history)
    
    @staticmethod
    def list(limit: int = 20) -> List[Dict]:
        """List history entries"""
        history = Config.load_json(Config.HISTORY_FILE) or []
        return history[-limit:]
    
    @staticmethod
    def get(entry_id: int) -> Optional[Dict]:
        """Get specific history entry"""
        history = Config.load_json(Config.HISTORY_FILE) or []
        for entry in history:
            if entry.get('id') == entry_id:
                return entry
        return None
    
    @staticmethod
    def clear():
        """Clear all history"""
        Config.save_json(Config.HISTORY_FILE, [])

class EnvironmentManager:
    """Manage environment variables"""
    
    @staticmethod
    def get_current() -> str:
        """Get current environment name"""
        env_file = Config.CONFIG_DIR / ".current_env"
        if env_file.exists():
            return env_file.read_text().strip()
        return "default"
    
    @staticmethod
    def set_current(name: str):
        """Set current environment"""
        env_file = Config.CONFIG_DIR / ".current_env"
        env_file.write_text(name)
    
    @staticmethod
    def list_envs() -> Dict[str, Dict]:
        """List all environments"""
        return Config.load_json(Config.ENV_FILE) or {"default": {}}
    
    @staticmethod
    def get_env(name: str) -> Dict[str, str]:
        """Get environment variables"""
        envs = EnvironmentManager.list_envs()
        return envs.get(name, {})
    
    @staticmethod
    def save_env(name: str, variables: Dict[str, str]):
        """Save environment variables"""
        envs = EnvironmentManager.list_envs()
        envs[name] = variables
        Config.save_json(Config.ENV_FILE, envs)
    
    @staticmethod
    def delete_env(name: str):
        """Delete environment"""
        envs = EnvironmentManager.list_envs()
        if name in envs:
            del envs[name]
            Config.save_json(Config.ENV_FILE, envs)
    
    @staticmethod
    def resolve_variables(text: str, env_vars: Dict[str, str]) -> str:
        """Resolve environment variables in text"""
        pattern = r'\{\{(\w+)\}\}'
        def replace(match):
            var_name = match.group(1)
            return env_vars.get(var_name, match.group(0))
        return re.sub(pattern, replace, text)

class CollectionManager:
    """Manage request collections"""
    
    @staticmethod
    def get_collection_path(name: str) -> Path:
        """Get path for collection file"""
        return Config.COLLECTIONS_DIR / f"{name}.json"
    
    @staticmethod
    def list_collections() -> List[str]:
        """List all collections"""
        collections = []
        for f in Config.COLLECTIONS_DIR.glob("*.json"):
            collections.append(f.stem)
        return sorted(collections)
    
    @staticmethod
    def load_collection(name: str) -> Optional[Dict]:
        """Load collection"""
        path = CollectionManager.get_collection_path(name)
        return Config.load_json(path)
    
    @staticmethod
    def save_collection(name: str, data: Dict):
        """Save collection"""
        path = CollectionManager.get_collection_path(name)
        Config.save_json(path, data)
    
    @staticmethod
    def delete_collection(name: str):
        """Delete collection"""
        path = CollectionManager.get_collection_path(name)
        if path.exists():
            path.unlink()

class DiffTool:
    """Simple diff tool for comparing responses"""
    
    @staticmethod
    def compare(text1: str, text2: str) -> str:
        """Compare two texts and show differences"""
        lines1 = text1.splitlines()
        lines2 = text2.splitlines()
        
        output = []
        output.append(f"{Colors.BOLD}--- Previous{Colors.RESET}")
        output.append(f"{Colors.BOLD}+++ Current{Colors.RESET}")
        output.append("")
        
        max_lines = max(len(lines1), len(lines2))
        
        for i in range(max_lines):
            line1 = lines1[i] if i < len(lines1) else None
            line2 = lines2[i] if i < len(lines2) else None
            
            if line1 is None:
                output.append(f"{Colors.GREEN}+ {line2}{Colors.RESET}")
            elif line2 is None:
                output.append(f"{Colors.RED}- {line1}{Colors.RESET}")
            elif line1 != line2:
                output.append(f"{Colors.RED}- {line1}{Colors.RESET}")
                output.append(f"{Colors.GREEN}+ {line2}{Colors.RESET}")
            else:
                output.append(f"  {line1}")
        
        return "\n".join(output)

class APIPulse:
    """Main APIPulse application"""
    
    def __init__(self):
        Config.init()
        self.client = HTTPClient()
        self.formatter = Formatter()
    
    def print_banner(self):
        """Print application banner"""
        banner = f"""
{Colors.CYAN}    ___    ____  ____{Colors.RESET}
{Colors.CYAN}   / _ \  / __ \/ __ \{Colors.RESET}
{Colors.CYAN}  / ___/ / /_/ / /_/ /{Colors.RESET}
{Colors.CYAN} /_/    / .___/ ____/ {Colors.RESET}
{Colors.CYAN}       /_/   /_/{Colors.YELLOW}     v{__version__}{Colors.RESET}
{Colors.DIM}  Lightweight HTTP API Testing Engine{Colors.RESET}
        """
        print(banner)
    
    def make_request(
        self,
        method: str,
        url: str,
        headers: Optional[List[str]] = None,
        data: Optional[str] = None,
        form: Optional[List[str]] = None,
        json_data: Optional[str] = None,
        env: Optional[str] = None,
        no_history: bool = False,
        timeout: int = 30
    ):
        """Execute HTTP request"""
        # Get environment variables
        env_name = env or EnvironmentManager.get_current()
        env_vars = EnvironmentManager.get_env(env_name)
        
        # Resolve variables in URL
        url = EnvironmentManager.resolve_variables(url, env_vars)
        
        # Parse headers
        parsed_headers = {}
        if headers:
            for header in headers:
                if ':' in header:
                    key, value = header.split(':', 1)
                    parsed_headers[key.strip()] = EnvironmentManager.resolve_variables(value.strip(), env_vars)
        
        # Prepare body
        body = None
        if json_data:
            parsed_headers['Content-Type'] = 'application/json'
            body = EnvironmentManager.resolve_variables(json_data, env_vars)
        elif data:
            body = EnvironmentManager.resolve_variables(data, env_vars)
        elif form:
            parsed_headers['Content-Type'] = 'application/x-www-form-urlencoded'
            form_data = {}
            for item in form:
                if '=' in item:
                    key, value = item.split('=', 1)
                    form_data[key] = EnvironmentManager.resolve_variables(value, env_vars)
            body = urllib.parse.urlencode(form_data)
        
        # Make request
        self.client.timeout = timeout
        
        print(f"\n{Colors.BOLD}{method.upper()}{Colors.RESET} {Colors.CYAN}{url}{Colors.RESET}")
        print(f"{Colors.DIM}Environment: {env_name}{Colors.RESET}")
        print("-" * 60)
        
        try:
            status_code, response_headers, response_body, duration = self.client.request(
                method, url, parsed_headers, body
            )
            
            # Print response
            print(f"\n{Colors.BOLD}Status:{Colors.RESET}  {Formatter.format_status(status_code)}")
            print(f"{Colors.BOLD}Time:{Colors.RESET}    {duration:.2f}ms")
            print(f"{Colors.BOLD}Size:{Colors.RESET}    {len(response_body)} bytes")
            
            # Print headers
            if response_headers:
                print(f"\n{Colors.BOLD}Headers:{Colors.RESET}")
                print(Formatter.format_headers(response_headers))
            
            # Print body
            if response_body:
                print(f"\n{Colors.BOLD}Body:{Colors.RESET}")
                content_type = response_headers.get('Content-Type', '')
                if 'application/json' in content_type:
                    print(Formatter.format_json(response_body))
                else:
                    print(Formatter.truncate(response_body))
            
            # Save to history
            if not no_history:
                HistoryManager.add({
                    'method': method.upper(),
                    'url': url,
                    'headers': parsed_headers,
                    'body': body,
                    'status_code': status_code,
                    'response_headers': response_headers,
                    'response_body': response_body,
                    'duration_ms': duration
                })
            
            return status_code, response_body
            
        except Exception as e:
            print(f"\n{Colors.RED}Error: {str(e)}{Colors.RESET}")
            return None, None
    
    def show_history(self, limit: int = 20):
        """Display request history"""
        history = HistoryManager.list(limit)
        
        if not history:
            print(f"{Colors.YELLOW}No history found.{Colors.RESET}")
            return
        
        print(f"\n{Colors.BOLD}Request History (last {len(history)} entries):{Colors.RESET}\n")
        print(f"{'ID':<6} {'Method':<8} {'Status':<8} {'Time':<10} {'URL'}")
        print("-" * 80)
        
        for entry in history:
            entry_id = entry.get('id', '-')
            method = entry.get('method', '-')
            status = entry.get('status_code', '-')
            duration = entry.get('duration_ms', 0)
            url = entry.get('url', '-')
            
            status_str = Formatter.format_status(status) if isinstance(status, int) else str(status)
            
            print(f"{entry_id:<6} {Colors.CYAN}{method:<8}{Colors.RESET} {status_str:<15} {duration:>6.1f}ms  {url[:40]}{'...' if len(url) > 40 else ''}")
    
    def show_history_detail(self, entry_id: int):
        """Show detailed history entry"""
        entry = HistoryManager.get(entry_id)
        
        if not entry:
            print(f"{Colors.RED}History entry #{entry_id} not found.{Colors.RESET}")
            return
        
        print(f"\n{Colors.BOLD}Request #{entry_id}{Colors.RESET}")
        print(f"{Colors.DIM}Timestamp: {entry.get('timestamp', 'Unknown')}{Colors.RESET}")
        print("-" * 60)
        
        print(f"\n{Colors.BOLD}Request:{Colors.RESET}")
        print(f"{entry.get('method', '-')} {entry.get('url', '-')}")
        
        if entry.get('headers'):
            print(f"\n{Colors.BOLD}Headers:{Colors.RESET}")
            for key, value in entry['headers'].items():
                print(f"  {key}: {value}")
        
        if entry.get('body'):
            print(f"\n{Colors.BOLD}Body:{Colors.RESET}")
            print(entry['body'][:500])
        
        print(f"\n{Colors.BOLD}Response:{Colors.RESET}")
        status = entry.get('status_code', '-')
        print(f"Status: {Formatter.format_status(status) if isinstance(status, int) else status}")
        print(f"Duration: {entry.get('duration_ms', 0):.2f}ms")
        
        if entry.get('response_body'):
            print(f"\n{Colors.BOLD}Response Body:{Colors.RESET}")
            body = entry['response_body']
            try:
                json.loads(body)
                print(Formatter.format_json(body))
            except:
                print(body[:1000])
    
    def run_collection(self, name: str, env: Optional[str] = None):
        """Run a request collection"""
        collection = CollectionManager.load_collection(name)
        
        if not collection:
            print(f"{Colors.RED}Collection '{name}' not found.{Colors.RESET}")
            return
        
        requests = collection.get('requests', [])
        print(f"\n{Colors.BOLD}Running Collection: {name}{Colors.RESET}")
        print(f"{Colors.DIM}Total requests: {len(requests)}{Colors.RESET}\n")
        
        results = []
        for i, req in enumerate(requests, 1):
            print(f"{Colors.CYAN}[{i}/{len(requests)}]{Colors.RESET} {req.get('method', 'GET')} {req.get('url', '')}")
            
            status, body = self.make_request(
                method=req.get('method', 'GET'),
                url=req.get('url', ''),
                headers=req.get('headers', []),
                data=req.get('data'),
                json_data=req.get('json'),
                env=env,
                no_history=True
            )
            
            results.append({
                'request': req,
                'status': status,
                'success': status is not None and 200 <= status < 300
            })
            
            if i < len(requests):
                time.sleep(collection.get('delay', 0) / 1000)
        
        # Summary
        passed = sum(1 for r in results if r['success'])
        failed = len(results) - passed
        
        print(f"\n{Colors.BOLD}Results:{Colors.RESET}")
        print(f"  {Colors.GREEN}Passed: {passed}{Colors.RESET}")
        print(f"  {Colors.RED}Failed: {failed}{Colors.RESET}")
        print(f"  Total: {len(results)}")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        prog='apipulse',
        description='APIPulse - Lightweight HTTP API Testing & Debugging Engine',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s get https://api.example.com/users
  %(prog)s post https://api.example.com/users -j '{"name": "John"}'
  %(prog)s put https://api.example.com/users/1 -d 'name=John'
  %(prog)s delete https://api.example.com/users/1
  %(prog)s history
  %(prog)s env list
        """
    )
    
    parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # HTTP methods
    for method in ['get', 'post', 'put', 'patch', 'delete', 'head', 'options']:
        p = subparsers.add_parser(method, help=f'{method.upper()} request')
        p.add_argument('url', help='Request URL')
        p.add_argument('-H', '--header', action='append', help='Request header (Key:Value)')
        p.add_argument('-d', '--data', help='Request body data')
        p.add_argument('-f', '--form', action='append', help='Form data (key=value)')
        p.add_argument('-j', '--json', dest='json_data', help='JSON data')
        p.add_argument('-e', '--env', help='Environment name')
        p.add_argument('--no-history', action='store_true', help='Do not save to history')
        p.add_argument('-t', '--timeout', type=int, default=30, help='Request timeout (seconds)')
    
    # History commands
    history_parser = subparsers.add_parser('history', help='View request history')
    history_parser.add_argument('-l', '--limit', type=int, default=20, help='Number of entries')
    history_parser.add_argument('-s', '--show', type=int, metavar='ID', help='Show detailed entry')
    history_parser.add_argument('--clear', action='store_true', help='Clear history')
    
    # Environment commands
    env_parser = subparsers.add_parser('env', help='Manage environments')
    env_subparsers = env_parser.add_subparsers(dest='env_command')
    
    env_list = env_subparsers.add_parser('list', help='List environments')
    env_show = env_subparsers.add_parser('show', help='Show environment')
    env_show.add_argument('name', nargs='?', help='Environment name')
    env_set = env_subparsers.add_parser('set', help='Set environment variable')
    env_set.add_argument('env_name', help='Environment name')
    env_set.add_argument('key', help='Variable key')
    env_set.add_argument('value', help='Variable value')
    env_use = env_subparsers.add_parser('use', help='Switch environment')
    env_use.add_argument('name', help='Environment name')
    env_del = env_subparsers.add_parser('delete', help='Delete environment')
    env_del.add_argument('name', help='Environment name')
    
    # Collection commands
    coll_parser = subparsers.add_parser('collection', help='Manage collections')
    coll_subparsers = coll_parser.add_subparsers(dest='coll_command')
    
    coll_list = coll_subparsers.add_parser('list', help='List collections')
    coll_run = coll_subparsers.add_parser('run', help='Run collection')
    coll_run.add_argument('name', help='Collection name')
    coll_run.add_argument('-e', '--env', help='Environment name')
    
    args = parser.parse_args()
    
    app = APIPulse()
    
    if not args.command:
        app.print_banner()
        parser.print_help()
        return
    
    # Handle HTTP methods
    if args.command in ['get', 'post', 'put', 'patch', 'delete', 'head', 'options']:
        app.make_request(
            method=args.command,
            url=args.url,
            headers=args.header,
            data=args.data,
            form=args.form,
            json_data=args.json_data,
            env=args.env,
            no_history=args.no_history,
            timeout=args.timeout
        )
    
    # Handle history
    elif args.command == 'history':
        if args.clear:
            HistoryManager.clear()
            print(f"{Colors.GREEN}History cleared.{Colors.RESET}")
        elif args.show:
            app.show_history_detail(args.show)
        else:
            app.show_history(args.limit)
    
    # Handle environments
    elif args.command == 'env':
        if args.env_command == 'list':
            envs = EnvironmentManager.list_envs()
            current = EnvironmentManager.get_current()
            print(f"\n{Colors.BOLD}Environments:{Colors.RESET}\n")
            for name in envs:
                prefix = f"{Colors.GREEN}*{Colors.RESET} " if name == current else "  "
                print(f"{prefix}{name}")
        
        elif args.env_command == 'show':
            name = args.name or EnvironmentManager.get_current()
            env_vars = EnvironmentManager.get_env(name)
            print(f"\n{Colors.BOLD}Environment: {name}{Colors.RESET}\n")
            if env_vars:
                for key, value in env_vars.items():
                    print(f"  {key}={value}")
            else:
                print(f"  {Colors.DIM}(empty){Colors.RESET}")
        
        elif args.env_command == 'set':
            env_vars = EnvironmentManager.get_env(args.env_name)
            env_vars[args.key] = args.value
            EnvironmentManager.save_env(args.env_name, env_vars)
            print(f"{Colors.GREEN}Set {args.key}={args.value} in environment '{args.env_name}'{Colors.RESET}")
        
        elif args.env_command == 'use':
            EnvironmentManager.set_current(args.name)
            print(f"{Colors.GREEN}Switched to environment '{args.name}'{Colors.RESET}")
        
        elif args.env_command == 'delete':
            EnvironmentManager.delete_env(args.name)
            print(f"{Colors.GREEN}Deleted environment '{args.name}'{Colors.RESET}")
        
        else:
            env_parser.print_help()
    
    # Handle collections
    elif args.command == 'collection':
        if args.coll_command == 'list':
            collections = CollectionManager.list_collections()
            print(f"\n{Colors.BOLD}Collections:{Colors.RESET}\n")
            for name in collections:
                print(f"  {name}")
        
        elif args.coll_command == 'run':
            app.run_collection(args.name, args.env)
        
        else:
            coll_parser.print_help()

if __name__ == '__main__':
    main()
