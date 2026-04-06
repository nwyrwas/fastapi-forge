# FastAPI Forge

CLI tool that scaffolds production-ready FastAPI projects.

## Installation

```bash
pip install fastapi-forge
```

## Usage

### Interactive mode

```bash
fastapi-forge init
```

### Non-interactive mode

```bash
fastapi-forge init \
  --name my-app \
  --db postgres \
  --auth jwt \
  --extras stripe,docker \
  --tests
```

### Options

| Flag | Description | Values |
|------|-------------|--------|
| `--name, -n` | Project name | lowercase, hyphens, digits |
| `--db` | Database backend | `postgres`, `sqlite` |
| `--auth` | Auth strategy | `jwt`, `jwt_google_oauth` |
| `--extras` | Optional features (comma-separated) | `stripe`, `resend`, `background_tasks`, `docker` |
| `--tests/--no-tests` | Include test scaffolding | default: yes |
| `--output-dir, -o` | Output directory | default: current dir |
| `--version, -v` | Show version | |

## Requirements

- Python 3.11+

## License

MIT
