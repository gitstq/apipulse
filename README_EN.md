# English

## 🎉 Introduction

**APIPulse** is a lightweight, zero-dependency terminal HTTP API testing and debugging engine designed for developers who value efficiency and simplicity. Inspired by popular tools like httpie and curl, APIPulse takes a step further by providing an integrated testing environment with request history, environment management, and collection-based testing capabilities.

### Why APIPulse?

- **🚀 Zero Dependencies**: Pure Python implementation using only standard library - no pip install headaches
- **⚡ Lightning Fast**: Minimal overhead, instant startup, perfect for rapid API testing
- **🎯 Developer-Friendly**: Intuitive command-line interface with syntax highlighting and formatted output
- **📊 Request History**: Automatically track and replay previous requests
- **🔧 Environment Management**: Switch between development, staging, and production environments seamlessly
- **📦 Collection Support**: Organize and run multiple API tests in batches
- **🌈 Beautiful Output**: Color-coded responses with JSON syntax highlighting

### Core Features

| Feature | Description |
|---------|-------------|
| **HTTP Methods** | Support for GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS |
| **Custom Headers** | Easy header management with variable substitution |
| **Request Body** | Support for raw data, form data, and JSON payloads |
| **Environment Variables** | Template-based variable substitution with `{{variable}}` syntax |
| **Request History** | Automatic tracking with detailed view and replay capability |
| **Collections** | Group and execute multiple requests as test suites |
| **SSL Control** | Option to disable SSL verification for testing |
| **Timeout Config** | Customizable request timeouts |

---

## ✨ Quick Start

### Requirements

- Python 3.7 or higher
- No external dependencies required

### Installation

#### Option 1: Direct Download

```bash
# Clone the repository
git clone https://github.com/gitstq/apipulse.git
cd apipulse

# Make executable and add to PATH
chmod +x apipulse.py
sudo cp apipulse.py /usr/local/bin/apipulse
```

#### Option 2: pip Install

```bash
pip install apipulse
```

#### Option 3: Standalone Script

Simply download `apipulse.py` and run it directly:

```bash
python apipulse.py --help
```

---

## 🚀 Usage

### Basic HTTP Requests

```bash
# GET request
apipulse get https://api.example.com/users

# POST with JSON data
apipulse post https://api.example.com/users -j '{"name": "John", "email": "john@example.com"}'

# POST with form data
apipulse post https://api.example.com/login -f username=admin -f password=secret

# PUT request
apipulse put https://api.example.com/users/1 -j '{"name": "Jane"}'

# DELETE request
apipulse delete https://api.example.com/users/1

# Custom headers
apipulse get https://api.example.com/protected -H "Authorization: Bearer token123" -H "X-API-Key: secret"
```

### Environment Management

```bash
# List environments
apipulse env list

# Create/set environment variable
apipulse env set production API_KEY your_secret_key

# Switch environment
apipulse env use production

# Show current environment variables
apipulse env show

# Use variables in requests (syntax: {{variable_name}})
apipulse get https://api.example.com/data -H "Authorization: Bearer {{API_KEY}}"
```

### Request History

```bash
# View recent requests
apipulse history

# View specific request details
apipulse history -s 42

# Clear history
apipulse history --clear
```

### Collections

```bash
# List collections
apipulse collection list

# Run a collection
apipulse collection run my-api-tests
```

---

## 📖 Detailed Guide

### Creating a Collection

Create a JSON file in `~/.apipulse/collections/my-api.json`:

```json
{
  "name": "My API Tests",
  "delay": 1000,
  "requests": [
    {
      "method": "GET",
      "url": "https://api.example.com/users",
      "headers": ["Accept: application/json"]
    },
    {
      "method": "POST",
      "url": "https://api.example.com/users",
      "headers": ["Content-Type: application/json"],
      "json": "{\"name\": \"Test User\"}"
    }
  ]
}
```

### Environment Variables File

Environments are stored in `~/.apipulse/environments.json`:

```json
{
  "development": {
    "BASE_URL": "http://localhost:3000",
    "API_KEY": "dev_key_123"
  },
  "production": {
    "BASE_URL": "https://api.example.com",
    "API_KEY": "prod_key_456"
  }
}
```

---

## 💡 Design Philosophy

APIPulse was built with the following principles:

1. **Simplicity**: No complex configuration, minimal learning curve
2. **Zero Dependencies**: Pure Python standard library for maximum portability
3. **Developer Experience**: Beautiful, readable output with syntax highlighting
4. **Flexibility**: Support for various authentication methods and data formats
5. **Productivity**: History and collections for efficient API testing workflows

---

## 📦 Building from Source

```bash
# Clone repository
git clone https://github.com/gitstq/apipulse.git
cd apipulse

# Build package
python setup.py sdist bdist_wheel

# Install locally
pip install -e .
```

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🔗 Links

- **GitHub**: https://github.com/gitstq/apipulse
- **Issues**: https://github.com/gitstq/apipulse/issues
- **Releases**: https://github.com/gitstq/apipulse/releases
