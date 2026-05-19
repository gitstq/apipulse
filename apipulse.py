#!/usr/bin/env python3
"""
APIPulse - Lightweight HTTP API Testing CLI Tool
A zero-dependency HTTP client with collection management, environments, and testing.

Author: APIPulse Team
License: MIT
Version: 1.0.0
"""

import argparse
import json
import os
import re
import sys
import urllib.request
import urllib.error
import urllib.parse
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union, Any
import ssl
import base64
import mimetypes
import uuid
import time

__version__ = "1.0.0"
__author__ = "APIPulse Team"

# Configuration
CONFIG_DIR = Path.home() / ".apipulse"
COLLECTIONS_DIR = CONFIG_DIR / "collections"
ENVIRONMENTS_DIR = CONFIG_DIR / "environments"
HISTORY_FILE = CONFIG_DIR / "history.json"
CONFIG_FILE = CONFIG_DIR / "config.json"

# ANSI Colors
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

# HTTP Methods
HTTP_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE"]

@dataclass
class Request:
    """HTTP Request model"""
    method: str
    url: str
    headers: Dict[str, str]
    params: Dict[str, str]
    data: Optional[str] = None
    json_data: Optional[Dict] = None
    files: Optional[Dict] = None
    timeout: int = 30
    allow_redirects: bool = True
    verify_ssl: bool = True
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Request":
        return cls(**data)

@dataclass
class Response:
    """HTTP Response model"""
    status_code: int
    headers: Dict[str, str]
    body: str
    url: str
    elapsed: float
    content_type: str = ""
    
    def to_dict(self) -> Dict:
        return {
            "status_code": self.status_code,
            "headers": self.headers,
            "body": self.body,
            "url": self.url,
            "elapsed": self.elapsed,
            "content_type": self.content_type
        }

@dataclass
class Environment:
    """Environment configuration"""
    name: str
    variables: Dict[str, str]
    base_url: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Environment":
        return cls(**data)

@dataclass
class CollectionItem:
    """Collection item (request)"""
    name: str
    request: Request
    description: str = ""
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "request": self.request.to_dict(),
            "description": self.description,
            "tags": self.tags
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "CollectionItem":
        return cls(
            name=data["name"],
            request=Request.from_dict(data["request"]),
            description=data.get("description", ""),
            tags=data.get("tags", [])
        )

@dataclass
class Collection:
    """Request collection"""
    name: str
    description: str
    items: List[CollectionItem]
    created_at: str
    updated_at: str
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "description": self.description,
            "items": [item.to_dict() for item in self.items],
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Collection":
        return cls(
            name=data["name"],
            description=data.get("description", ""),
            items=[CollectionItem.from_dict(item) for item in data.get("items", [])],
            created_at=data.get("created_at", datetime.now().isoformat()),
            updated_at=data.get("updated_at", datetime.now().isoformat())
        )

class ConfigManager:
    """Manage configuration files"""
    
    @staticmethod
    def init():
        """Initialize configuration directories"""
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        COLLECTIONS_DIR.mkdir(exist_ok=True)
        ENVIRONMENTS_DIR.mkdir(exist_ok=True)
        
        if not CONFIG_FILE.exists():
            ConfigManager.save_config({
                "current_env": None,
                "version": __version__,
                "default_timeout": 30,
                "save_history": True,
                "max_history": 100
            })
    
    @staticmethod
    def get_config() -> Dict:
        """Get configuration"""
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        return {}
    
    @staticmethod
    def save_config(config: Dict):
        """Save configuration"""
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2)
    
    @staticmethod
    def get_current_env() -> Optional[str]:
        """Get current environment name"""
        config = ConfigManager.get_config()
        return config.get("current_env")
    
    @staticmethod
    def set_current_env(env_name: Optional[str]):
        """Set current environment"""
        config = ConfigManager.get_config()
        config["current_env"] = env_name
        ConfigManager.save_config(config)

class EnvironmentManager:
    """Manage environments"""
    
    @staticmethod
    def create(name: str, variables: Dict[str, str] = None, base_url: str = None) -> Environment:
        """Create a new environment"""
        env = Environment(
            name=name,
            variables=variables or {},
            base_url=base_url
        )
        EnvironmentManager.save(env)
        return env
    
    @staticmethod
    def save(env: Environment):
        """Save environment to file"""
        env_file = ENVIRONMENTS_DIR / f"{env.name}.json"
        with open(env_file, "w") as f:
            json.dump(env.to_dict(), f, indent=2)
    
    @staticmethod
    def load(name: str) -> Optional[Environment]:
        """Load environment from file"""
        env_file = ENVIRONMENTS_DIR / f"{name}.json"
        if env_file.exists():
            with open(env_file, "r") as f:
                return Environment.from_dict(json.load(f))
        return None
    
    @staticmethod
    def list() -> List[str]:
        """List all environments"""
        if not ENVIRONMENTS_DIR.exists():
            return []
        return [f.stem for f in ENVIRONMENTS_DIR.glob("*.json")]
    
    @staticmethod
    def delete(name: str) -> bool:
        """Delete environment"""
        env_file = ENVIRONMENTS_DIR / f"{name}.json"
        if env_file.exists():
            env_file.unlink()
            return True
        return False
    
    @staticmethod
    def get_current() -> Optional[Environment]:
        """Get current active environment"""
        current_name = ConfigManager.get_current_env()
        if current_name:
            return EnvironmentManager.load(current_name)
        return None

class CollectionManager:
    """Manage request collections"""
    
    @staticmethod
    def create(name: str, description: str = "") -> Collection:
        """Create a new collection"""
        collection = Collection(
            name=name,
            description=description,
            items=[],
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        CollectionManager.save(collection)
        return collection
    
    @staticmethod
    def save(collection: Collection):
        """Save collection to file"""
        collection.updated_at = datetime.now().isoformat()
        coll_file = COLLECTIONS_DIR / f"{collection.name}.json"
        with open(coll_file, "w") as f:
            json.dump(collection.to_dict(), f, indent=2)
    
    @staticmethod
    def load(name: str) -> Optional[Collection]:
        """Load collection from file"""
        coll_file = COLLECTIONS_DIR / f"{name}.json"
        if coll_file.exists():
            with open(coll_file, "r") as f:
                return Collection.from_dict(json.load(f))
        return None
    
    @staticmethod
    def list() -> List[str]:
        """List all collections"""
        if not COLLECTIONS_DIR.exists():
            return []
        return [f.stem for f in COLLECTIONS_DIR.glob("*.json")]
    
    @staticmethod
    def delete(name: str) -> bool:
        """Delete collection"""
        coll_file = COLLECTIONS_DIR / f"{name}.json"
        if coll_file.exists():
            coll_file.unlink()
            return True
        return False
    
    @staticmethod
    def add_request(collection_name: str, item: CollectionItem):
        """Add request to collection"""
        collection = CollectionManager.load(collection_name)
        if collection:
            collection.items.append(item)
            CollectionManager.save(collection)
            return True
        return False

class HistoryManager:
    """Manage request history"""
    
    @staticmethod
    def add(request: Request, response: Response):
        """Add entry to history"""
        config = ConfigManager.get_config()
        if not config.get("save_history", True):
            return
        
        history = HistoryManager.get_all()
        entry = {
            "id": str(uuid.uuid4())[:8],
            "timestamp": datetime.now().isoformat(),
            "request": request.to_dict(),
            "response": {
                "status_code": response.status_code,
                "elapsed": response.elapsed,
                "content_type": response.content_type
            }
        }
        history.insert(0, entry)
        
        # Limit history size
        max_history = config.get("max_history", 100)
        history = history[:max_history]
        
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=2)
    
    @staticmethod
    def get_all() -> List[Dict]:
        """Get all history entries"""
        if HISTORY_FILE.exists():
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        return []
    
    @staticmethod
    def get_by_id(entry_id: str) -> Optional[Dict]:
        """Get history entry by ID"""
        history = HistoryManager.get_all()
        for entry in history:
            if entry["id"] == entry_id:
                return entry
        return None
    
    @staticmethod
    def clear():
        """Clear all history"""
        if HISTORY_FILE.exists():
            HISTORY_FILE.unlink()

class VariableResolver:
    """Resolve variables in strings"""
    
    DYNAMIC_VARIABLES = {
        "{{$timestamp}}": lambda: str(int(time.time())),
        "{{$uuid}}": lambda: str(uuid.uuid4()),
        "{{$randomInt}}": lambda: str(uuid.uuid4().int % 10000),
        "{{$isoTimestamp}}": lambda: datetime.now().isoformat(),
    }
    
    @staticmethod
    def resolve(text: str, env: Optional[Environment] = None) -> str:
        """Resolve variables in text"""
        if not text:
            return text
        
        result = text
        
        # Resolve dynamic variables
        for var, func in VariableResolver.DYNAMIC_VARIABLES.items():
            if var in result:
                result = result.replace(var, func())
        
        # Resolve environment variables
        if env:
            for key, value in env.variables.items():
                placeholder = f"{{{{{key}}}}}"
                if placeholder in result:
                    result = result.replace(placeholder, value)
            
            # Resolve base_url
            if env.base_url and "{{base_url}}" in result:
                result = result.replace("{{base_url}}", env.base_url)
        
        return result

class HTTPClient:
    """HTTP client for making requests"""
    
    @staticmethod
    def make_request(request: Request) -> Response:
        """Make HTTP request"""
        start_time = time.time()
        
        # Build URL with query parameters
        url_parts = list(urllib.parse.urlparse(request.url))
        if request.params:
            query = urllib.parse.parse_qs(url_parts[4])
            query.update(request.params)
            url_parts[4] = urllib.parse.urlencode(query, doseq=True)
        url = urllib.parse.urlunparse(url_parts)
        
        # Create request
        req = urllib.request.Request(url, method=request.method)
        
        # Add headers
        for key, value in request.headers.items():
            req.add_header(key, value)
        
        # Add body
        if request.json_data:
            body = json.dumps(request.json_data).encode("utf-8")
            req.add_header("Content-Type", "application/json")
            req.data = body
        elif request.data:
            if isinstance(request.data, str):
                req.data = request.data.encode("utf-8")
            else:
                req.data = request.data
        
        # Configure SSL
        ssl_context = ssl.create_default_context()
        if not request.verify_ssl:
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
        
        # Make request
        try:
            with urllib.request.urlopen(req, timeout=request.timeout, context=ssl_context) as resp:
                elapsed = time.time() - start_time
                body = resp.read().decode("utf-8")
                headers = dict(resp.headers)
                content_type = headers.get("Content-Type", "")
                
                return Response(
                    status_code=resp.status,
                    headers=headers,
                    body=body,
                    url=resp.url,
                    elapsed=elapsed,
                    content_type=content_type
                )
        except urllib.error.HTTPError as e:
            elapsed = time.time() - start_time
            body = e.read().decode("utf-8") if e.fp else ""
            headers = dict(e.headers) if e.headers else {}
            
            return Response(
                status_code=e.code,
                headers=headers,
                body=body,
                url=url,
                elapsed=elapsed,
                content_type=headers.get("Content-Type", "")
            )

class OutputFormatter:
    """Format output for display"""
    
    @staticmethod
    def format_response(response: Response, verbose: bool = False, headers_only: bool = False):
        """Format and print response"""
        # Status line
        status_color = Colors.GREEN if 200 <= response.status_code < 300 else \
                       Colors.YELLOW if 300 <= response.status_code < 400 else Colors.RED
        
        print(f"\n{Colors.BOLD}{status_color}HTTP {response.status_code}{Colors.RESET}")
        print(f"{Colors.DIM}Time: {response.elapsed:.3f}s | URL: {response.url}{Colors.RESET}\n")
        
        # Headers
        if verbose or headers_only:
            print(f"{Colors.BOLD}Headers:{Colors.RESET}")
            for key, value in response.headers.items():
                print(f"  {Colors.CYAN}{key}:{Colors.RESET} {value}")
            print()
        
        if headers_only:
            return
        
        # Body
        if response.body:
            print(f"{Colors.BOLD}Body:{Colors.RESET}")
            body = response.body
            
            # Try to format JSON
            if "application/json" in response.content_type:
                try:
                    parsed = json.loads(body)
                    body = json.dumps(parsed, indent=2, ensure_ascii=False)
                except json.JSONDecodeError:
                    pass
            
            print(body)
        
        print()
    
    @staticmethod
    def format_curl(request: Request) -> str:
        """Generate cURL command from request"""
        parts = ["curl"]
        
        # Method
        if request.method != "GET":
            parts.extend(["-X", request.method])
        
        # Headers
        for key, value in request.headers.items():
            parts.extend(["-H", f"'{key}: {value}'"])
        
        # Data
        if request.json_data:
            parts.extend(["-d", f"'{json.dumps(request.json_data)}'"])
        elif request.data:
            parts.extend(["-d", f"'{request.data}'"])
        
        # URL
        parts.append(f"'{request.url}'")
        
        return " ".join(parts)

class AssertionEngine:
    """Test assertions on responses"""
    
    @staticmethod
    def assert_status(response: Response, expected: str) -> tuple[bool, str]:
        """Assert status code"""
        try:
            if ":" in expected:
                op, val = expected.split(":")
                val = int(val)
                if op == "eq":
                    passed = response.status_code == val
                elif op == "gt":
                    passed = response.status_code > val
                elif op == "lt":
                    passed = response.status_code < val
                elif op == "gte":
                    passed = response.status_code >= val
                elif op == "lte":
                    passed = response.status_code <= val
                else:
                    passed = response.status_code == int(expected)
            else:
                passed = response.status_code == int(expected)
            
            return passed, f"Status {response.status_code} {'==' if passed else '!='} {expected}"
        except ValueError:
            return False, f"Invalid status assertion: {expected}"
    
    @staticmethod
    def assert_json(response: Response, path: str, expected: Any = None) -> tuple[bool, str]:
        """Assert JSON path"""
        try:
            data = json.loads(response.body)
            
            # Simple path navigation (e.g., "data.users.0.name")
            current = data
            for key in path.split("."):
                if isinstance(current, dict):
                    if key not in current:
                        return False, f"Path '{path}' not found"
                    current = current[key]
                elif isinstance(current, list):
                    try:
                        idx = int(key)
                        current = current[idx]
                    except (ValueError, IndexError):
                        return False, f"Invalid array index: {key}"
                else:
                    return False, f"Cannot navigate path '{path}'"
            
            if expected is not None:
                passed = str(current) == str(expected)
                return passed, f"JSON {path} = {current} {'==' if passed else '!='} {expected}"
            
            return True, f"JSON path '{path}' exists: {current}"
        except json.JSONDecodeError:
            return False, "Response is not valid JSON"
        except Exception as e:
            return False, f"JSON assertion error: {e}"
    
    @staticmethod
    def assert_header(response: Response, header: str, expected: str = None) -> tuple[bool, str]:
        """Assert header exists or has value"""
        header_lower = header.lower()
        headers_lower = {k.lower(): v for k, v in response.headers.items()}
        
        if header_lower not in headers_lower:
            return False, f"Header '{header}' not found"
        
        if expected:
            actual = headers_lower[header_lower]
            passed = actual == expected
            return passed, f"Header {header} = {actual} {'==' if passed else '!='} {expected}"
        
        return True, f"Header '{header}' exists"
    
    @staticmethod
    def assert_time(response: Response, max_time: float) -> tuple[bool, str]:
        """Assert response time"""
        passed = response.elapsed <= max_time
        return passed, f"Time {response.elapsed:.3f}s {'<=' if passed else '>'} {max_time}s"

def parse_request_items(items: List[str]) -> tuple[Dict, Dict, Dict]:
    """Parse request items into headers, params, and data"""
    headers = {}
    params = {}
    data = {}
    
    for item in items:
        # Header: Name:Value
        if ":" in item and not item.startswith("http"):
            parts = item.split(":", 1)
            if len(parts) == 2:
                key, value = parts
                # Check if it's a query param (starts with ?)
                if key.startswith("?"):
                    params[key[1:]] = value
                else:
                    headers[key] = value
        # Data: name=value
        elif "=" in item:
            key, value = item.split("=", 1)
            data[key] = value
    
    return headers, params, data

def build_request(args) -> Request:
    """Build request from arguments"""
    method = args.method.upper()
    url = args.url
    
    # Parse request items
    headers, params, data = parse_request_items(args.items)
    
    # Add default headers
    if "User-Agent" not in headers:
        headers["User-Agent"] = f"APIPulse/{__version__}"
    
    # Handle JSON data
    json_data = None
    if args.json:
        json_data = json.loads(args.json)
        headers["Content-Type"] = "application/json"
    elif data and method in ["POST", "PUT", "PATCH"]:
        # Form data
        headers["Content-Type"] = "application/x-www-form-urlencoded"
        data_str = urllib.parse.urlencode(data)
    else:
        data_str = None
        params.update(data)
    
    # Resolve environment variables
    env = EnvironmentManager.get_current()
    url = VariableResolver.resolve(url, env)
    headers = {k: VariableResolver.resolve(v, env) for k, v in headers.items()}
    params = {k: VariableResolver.resolve(v, env) for k, v in params.items()}
    
    return Request(
        method=method,
        url=url,
        headers=headers,
        params=params,
        data=data_str,
        json_data=json_data,
        timeout=args.timeout
    )

def run_request(args):
    """Execute HTTP request"""
    request = build_request(args)
    
    # Show cURL equivalent if requested
    if args.curl:
        curl_cmd = OutputFormatter.format_curl(request)
        print(f"{Colors.BOLD}cURL command:{Colors.RESET}")
        print(curl_cmd)
        return
    
    # Make request
    print(f"{Colors.DIM}Sending {request.method} request to {request.url}...{Colors.RESET}")
    response = HTTPClient.make_request(request)
    
    # Save to history
    HistoryManager.add(request, response)
    
    # Display response
    OutputFormatter.format_response(response, args.verbose, args.headers)
    
    # Run assertions
    if args.assert_:
        print(f"{Colors.BOLD}Assertions:{Colors.RESET}")
        all_passed = True
        for assertion in args.assert_:
            if assertion.startswith("status:"):
                passed, msg = AssertionEngine.assert_status(response, assertion[7:])
            elif assertion.startswith("json:"):
                parts = assertion[5:].split("=", 1)
                path = parts[0]
                expected = parts[1] if len(parts) > 1 else None
                passed, msg = AssertionEngine.assert_json(response, path, expected)
            elif assertion.startswith("header:"):
                parts = assertion[7:].split("=", 1)
                header = parts[0]
                expected = parts[1] if len(parts) > 1 else None
                passed, msg = AssertionEngine.assert_header(response, header, expected)
            elif assertion.startswith("time:"):
                passed, msg = AssertionEngine.assert_time(response, float(assertion[5:]))
            else:
                passed, msg = False, f"Unknown assertion: {assertion}"
            
            status = f"{Colors.GREEN}✓ PASS{Colors.RESET}" if passed else f"{Colors.RED}✗ FAIL{Colors.RESET}"
            print(f"  {status} {msg}")
            all_passed = all_passed and passed
        
        if not all_passed:
            sys.exit(1)

def cmd_collection(args):
    """Handle collection commands"""
    if args.collection_cmd == "create":
        collection = CollectionManager.create(args.name, args.description or "")
        print(f"{Colors.GREEN}✓ Created collection '{collection.name}'{Colors.RESET}")
    
    elif args.collection_cmd == "list":
        collections = CollectionManager.list()
        if collections:
            print(f"{Colors.BOLD}Collections:{Colors.RESET}")
            for name in collections:
                print(f"  • {name}")
        else:
            print(f"{Colors.DIM}No collections found{Colors.RESET}")
    
    elif args.collection_cmd == "delete":
        if CollectionManager.delete(args.name):
            print(f"{Colors.GREEN}✓ Deleted collection '{args.name}'{Colors.RESET}")
        else:
            print(f"{Colors.RED}✗ Collection '{args.name}' not found{Colors.RESET}")
    
    elif args.collection_cmd == "add":
        request = build_request(args)
        item = CollectionItem(
            name=args.request_name,
            request=request,
            description=args.description or ""
        )
        if CollectionManager.add_request(args.collection_name, item):
            print(f"{Colors.GREEN}✓ Added request '{args.request_name}' to collection '{args.collection_name}'{Colors.RESET}")
        else:
            print(f"{Colors.RED}✗ Collection '{args.collection_name}' not found{Colors.RESET}")
    
    elif args.collection_cmd == "run":
        collection = CollectionManager.load(args.collection_name)
        if not collection:
            print(f"{Colors.RED}✗ Collection '{args.collection_name}' not found{Colors.RESET}")
            return
        
        # Find request
        request_item = None
        for item in collection.items:
            if item.name == args.request_name:
                request_item = item
                break
        
        if not request_item:
            print(f"{Colors.RED}✗ Request '{args.request_name}' not found in collection{Colors.RESET}")
            return
        
        # Execute request
        request = request_item.request
        print(f"{Colors.DIM}Sending {request.method} request to {request.url}...{Colors.RESET}")
        response = HTTPClient.make_request(request)
        HistoryManager.add(request, response)
        OutputFormatter.format_response(response, args.verbose, args.headers)
    
    elif args.collection_cmd == "show":
        collection = CollectionManager.load(args.name)
        if not collection:
            print(f"{Colors.RED}✗ Collection '{args.name}' not found{Colors.RESET}")
            return
        
        print(f"{Colors.BOLD}Collection: {collection.name}{Colors.RESET}")
        print(f"Description: {collection.description}")
        print(f"Created: {collection.created_at}")
        print(f"Updated: {collection.updated_at}")
        print(f"\n{Colors.BOLD}Requests:{Colors.RESET}")
        for item in collection.items:
            req = item.request
            print(f"  • {item.name}: {req.method} {req.url}")

def cmd_env(args):
    """Handle environment commands"""
    if args.env_cmd == "create":
        variables = {}
        if args.var:
            for var in args.var:
                key, value = var.split("=", 1)
                variables[key] = value
        
        env = EnvironmentManager.create(args.name, variables, args.base_url)
        print(f"{Colors.GREEN}✓ Created environment '{env.name}'{Colors.RESET}")
    
    elif args.env_cmd == "list":
        envs = EnvironmentManager.list()
        current = ConfigManager.get_current_env()
        if envs:
            print(f"{Colors.BOLD}Environments:{Colors.RESET}")
            for name in envs:
                marker = f" {Colors.GREEN}(current){Colors.RESET}" if name == current else ""
                print(f"  • {name}{marker}")
        else:
            print(f"{Colors.DIM}No environments found{Colors.RESET}")
    
    elif args.env_cmd == "use":
        if EnvironmentManager.load(args.name):
            ConfigManager.set_current_env(args.name)
            print(f"{Colors.GREEN}✓ Switched to environment '{args.name}'{Colors.RESET}")
        else:
            print(f"{Colors.RED}✗ Environment '{args.name}' not found{Colors.RESET}")
    
    elif args.env_cmd == "delete":
        if EnvironmentManager.delete(args.name):
            current = ConfigManager.get_current_env()
            if current == args.name:
                ConfigManager.set_current_env(None)
            print(f"{Colors.GREEN}✓ Deleted environment '{args.name}'{Colors.RESET}")
        else:
            print(f"{Colors.RED}✗ Environment '{args.name}' not found{Colors.RESET}")
    
    elif args.env_cmd == "show":
        env = EnvironmentManager.load(args.name)
        if not env:
            print(f"{Colors.RED}✗ Environment '{args.name}' not found{Colors.RESET}")
            return
        
        print(f"{Colors.BOLD}Environment: {env.name}{Colors.RESET}")
        print(f"Base URL: {env.base_url or '(none)'}")
        print(f"\n{Colors.BOLD}Variables:{Colors.RESET}")
        for key, value in env.variables.items():
            print(f"  {key} = {value}")

def cmd_history(args):
    """Handle history commands"""
    if args.history_cmd == "list" or args.history_cmd is None:
        history = HistoryManager.get_all()
        if history:
            print(f"{Colors.BOLD}Request History:{Colors.RESET}")
            for entry in history[:args.limit]:
                req = entry["request"]
                resp = entry["response"]
                status_color = Colors.GREEN if 200 <= resp["status_code"] < 300 else Colors.RED
                print(f"  {entry['id']} | {req['method']} {req['url'][:50]}... | {status_color}{resp['status_code']}{Colors.RESET} | {resp['elapsed']:.3f}s")
        else:
            print(f"{Colors.DIM}No history found{Colors.RESET}")
    
    elif args.history_cmd == "show":
        entry = HistoryManager.get_by_id(args.id)
        if entry:
            req = entry["request"]
            resp = entry["response"]
            print(f"{Colors.BOLD}Request {entry['id']}{Colors.RESET}")
            print(f"Timestamp: {entry['timestamp']}")
            print(f"Method: {req['method']}")
            print(f"URL: {req['url']}")
            print(f"Status: {resp['status_code']}")
            print(f"Time: {resp['elapsed']:.3f}s")
        else:
            print(f"{Colors.RED}✗ History entry '{args.id}' not found{Colors.RESET}")
    
    elif args.history_cmd == "replay":
        entry = HistoryManager.get_by_id(args.id)
        if entry:
            request = Request.from_dict(entry["request"])
            print(f"{Colors.DIM}Replaying request {args.id}: {request.method} {request.url}...{Colors.RESET}")
            response = HTTPClient.make_request(request)
            HistoryManager.add(request, response)
            OutputFormatter.format_response(response, args.verbose, args.headers)
        else:
            print(f"{Colors.RED}✗ History entry '{args.id}' not found{Colors.RESET}")
    
    elif args.history_cmd == "clear":
        HistoryManager.clear()
        print(f"{Colors.GREEN}✓ History cleared{Colors.RESET}")

def create_parser():
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="apipulse",
        description="APIPulse - Lightweight HTTP API Testing CLI Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  apipulse GET https://api.example.com/users
  apipulse POST https://api.example.com/users name=John email=john@example.com
  apipulse GET https://api.example.com/users Authorization:"Bearer token"
  apipulse GET https://api.example.com/users --assert status:200
  apipulse collection create my-api
  apipulse env create production --base-url https://api.prod.com
        """
    )
    
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Request command
    request_parser = subparsers.add_parser("request", help="Make HTTP request", aliases=["req"])
    request_parser.add_argument("method", choices=HTTP_METHODS + [m.lower() for m in HTTP_METHODS], 
                                help="HTTP method")
    request_parser.add_argument("url", help="Request URL")
    request_parser.add_argument("items", nargs="*", help="Headers, params, or data (key=value or Header:Value)")
    request_parser.add_argument("-j", "--json", help="JSON data (as string)")
    request_parser.add_argument("-t", "--timeout", type=int, default=30, help="Request timeout (seconds)")
    request_parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    request_parser.add_argument("-H", "--headers", action="store_true", help="Show headers only")
    request_parser.add_argument("--curl", action="store_true", help="Output cURL command")
    request_parser.add_argument("-a", "--assert", dest="assert_", action="append", 
                               help="Add assertion (status:200, json:key=value, header:name, time:1.0)")
    request_parser.set_defaults(func=run_request)
    
    # Collection commands
    collection_parser = subparsers.add_parser("collection", help="Manage collections", aliases=["coll"])
    collection_subparsers = collection_parser.add_subparsers(dest="collection_cmd", help="Collection commands")
    
    coll_create = collection_subparsers.add_parser("create", help="Create collection")
    coll_create.add_argument("name", help="Collection name")
    coll_create.add_argument("-d", "--description", help="Collection description")
    
    coll_list = collection_subparsers.add_parser("list", help="List collections")
    
    coll_delete = collection_subparsers.add_parser("delete", help="Delete collection")
    coll_delete.add_argument("name", help="Collection name")
    
    coll_add = collection_subparsers.add_parser("add", help="Add request to collection")
    coll_add.add_argument("collection_name", help="Collection name")
    coll_add.add_argument("request_name", help="Request name")
    coll_add.add_argument("method", choices=HTTP_METHODS + [m.lower() for m in HTTP_METHODS])
    coll_add.add_argument("url", help="Request URL")
    coll_add.add_argument("items", nargs="*", help="Headers, params, or data")
    coll_add.add_argument("-d", "--description", help="Request description")
    coll_add.add_argument("-j", "--json", help="JSON data")
    coll_add.add_argument("-v", "--verbose", action="store_true")
    coll_add.add_argument("-H", "--headers", action="store_true")
    
    coll_run = collection_subparsers.add_parser("run", help="Run request from collection")
    coll_run.add_argument("collection_name", help="Collection name")
    coll_run.add_argument("request_name", help="Request name")
    coll_run.add_argument("-v", "--verbose", action="store_true")
    coll_run.add_argument("-H", "--headers", action="store_true")
    
    coll_show = collection_subparsers.add_parser("show", help="Show collection details")
    coll_show.add_argument("name", help="Collection name")
    
    collection_parser.set_defaults(func=cmd_collection)
    
    # Environment commands
    env_parser = subparsers.add_parser("environment", help="Manage environments", aliases=["env"])
    env_subparsers = env_parser.add_subparsers(dest="env_cmd", help="Environment commands")
    
    env_create = env_subparsers.add_parser("create", help="Create environment")
    env_create.add_argument("name", help="Environment name")
    env_create.add_argument("--base-url", help="Base URL")
    env_create.add_argument("-v", "--var", action="append", help="Variable (key=value)")
    
    env_list = env_subparsers.add_parser("list", help="List environments")
    
    env_use = env_subparsers.add_parser("use", help="Switch environment")
    env_use.add_argument("name", help="Environment name")
    
    env_delete = env_subparsers.add_parser("delete", help="Delete environment")
    env_delete.add_argument("name", help="Environment name")
    
    env_show = env_subparsers.add_parser("show", help="Show environment details")
    env_show.add_argument("name", help="Environment name")
    
    env_parser.set_defaults(func=cmd_env)
    
    # History commands
    history_parser = subparsers.add_parser("history", help="Manage history", aliases=["hist"])
    history_subparsers = history_parser.add_subparsers(dest="history_cmd", help="History commands")
    
    hist_list = history_subparsers.add_parser("list", help="List history")
    hist_list.add_argument("-l", "--limit", type=int, default=20, help="Limit results")
    
    hist_show = history_subparsers.add_parser("show", help="Show history entry")
    hist_show.add_argument("id", help="History entry ID")
    
    hist_replay = history_subparsers.add_parser("replay", help="Replay history entry")
    hist_replay.add_argument("id", help="History entry ID")
    hist_replay.add_argument("-v", "--verbose", action="store_true")
    hist_replay.add_argument("-H", "--headers", action="store_true")
    
    hist_clear = history_subparsers.add_parser("clear", help="Clear history")
    
    history_parser.set_defaults(func=cmd_history)
    
    return parser, request_parser

def main():
    """Main entry point"""
    # Initialize config
    ConfigManager.init()
    
    parser, request_parser = create_parser()
    
    # Check if first arg is an HTTP method (direct request mode)
    if len(sys.argv) > 1:
        first_arg = sys.argv[1].upper()
        if first_arg in HTTP_METHODS:
            # Direct request mode - parse as request command
            args = request_parser.parse_args(sys.argv[1:])
            args.command = "request"
            run_request(args)
            return
    
    # Normal parsing
    args = parser.parse_args()
    
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
