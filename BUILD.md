# Building from Source

Run `make help` to inspect available Makefile targets.

## Environment Setup

Create and activate a virtual environment:

```bash
# Windows (PowerShell)
python -m venv .venv
. .venv\Scripts\Activate.ps1

# Linux / macOS (Bash)
python3 -m venv .venv
source .venv/bin/activate
```

## Install Dependencies

```bash
make deps
```

## CLI Reference and Running from Source

### Generating Autograders (`autograder-gen`)

```text
usage: autograder-gen [TARGET ...] [-h] [--version] [--description]

Generate Gradescope autograder script from YAML configuration.

positional arguments:
  TARGET          Configuration YAML file(s) or directories with
                  config.yaml inside (default: ./config.yaml)

options:
  -h, --help      show this help message and exit
  --version       show program's version number and exit
  --description   Generate description.docx for the assessment
```

Examples:

```bash
# Single config, directory with config.yaml, or current directory
autograder-gen lab/config.yaml
autograder-gen lab
autograder-gen

# Multiple configs, directories, or parent folder containing subfolders
autograder-gen lab1/config.yaml lab2/config.yaml
autograder-gen lab1/ lab2/
autograder-gen path/to/assignments/

# Run directly from source (with optional description.docx export)
python autograder_gen/cli_gen.py tests/examples/python/config.yaml
python autograder_gen/cli_gen.py tests/examples/python/config.yaml --description
python autograder_gen/cli_gen.py tests/examples
```

### Running Autograders (`autograder-run`)

```text
usage: autograder-run [TARGET ...] [-h] [--version]

Run Gradescope autograder.zip at a folder against solution/ folder and stub submissions.

positional arguments:
  TARGET      Configuration YAML file(s) or directories with config.yaml
              inside (default: ./config.yaml)

options:
  -h, --help  show this help message and exit
  --version   show program's version number and exit
```

Examples:

```bash
autograder-run tests/examples/python
autograder-run tests/examples/python/config.yaml
autograder-run
autograder-run tests/examples

# Run directly from source
python autograder_gen/cli_run.py tests/examples/python/config.yaml
python autograder_gen/cli_run.py tests/examples
```

### Web Interface

Run `autograder_gen/web/app.py` directly to start the web server:

```bash
python autograder_gen/web/app.py
```

Or run via Makefile:

```bash
make serve
```

## Testing

Run the test suite:

```bash
make test
```

Or invoke pytest directly:

```bash
python -m pytest
```

## Formatting

Format Python code using Black:

```bash
make format
```

## Building Distribution Packages

Build wheel and verify with twine:

```bash
make wheel
```

## Web Deployment

- **Vercel:** Import this repository into Vercel; [api/index.py](api/index.py) exposes the Flask app for Vercel's Python runtime using dependencies from [pyproject.toml](pyproject.toml).
- **WSGI (Gunicorn / Apache `mod_wsgi`):** See [autograder_gen/web/wsgi/README.md](autograder_gen/web/wsgi/README.md).

Run `make help` to see all available Makefile targets.
