# Getting Started

## Prerequisites

### Python 3.9+
Check your Python version:
```bash
python3 --version
```

### Git
```bash
git --version
```

## Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd datagrid-react
```

### 2. Install System Dependencies

#### Ubuntu/Debian
```bash
sudo apt update
sudo apt install python3-venv python3-pip
```

#### macOS
```bash
# Python 3 should come with venv
# If not, install Python via Homebrew:
brew install python@3.11
```

#### Fedora/RHEL
```bash
sudo dnf install python3-pip
```

#### Windows
```powershell
# Install Python from python.org (includes venv)
# Or use Windows Package Manager:
winget install Python.Python.3.11
```

### 3. Install Node.js (Optional - for dev tools only)

#### Using nvm (Recommended)
```bash
# Install nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash

# Restart terminal, then:
nvm install
nvm use
```

#### Without nvm
* **Ubuntu/Debian**: `sudo apt install nodejs npm`
* **macOS**: `brew install node`
* **Windows**: Download from https://nodejs.org/

### 4. Install Project Dependencies
```bash
make install
```

This will:
* Create Python virtual environment at `.venv/`
* Install Python packages: ipyreact, ipydatagrid, pandas, jupyterlab, jupyterlite, nbformat, pytest-bdd, pytest-splinter, nbcelltests
* Install Node.js packages if `package.json` exists (currently not in use, reserved for future ESLint/Prettier)

### 5. Activate Virtual Environment
```bash
source .venv/bin/activate
```

On Windows:
```powershell
.venv\Scripts\activate
```

## Quick Start

### Create and Open Notebook
```bash
make notebook
```

This will:
1. Create `notebook.ipynb` with starter code
2. Load sample data from `tests/samples.csv`
3. Open in JupyterLab (or Jupyter Notebook)

### Manual Notebook Creation
```bash
source .venv/bin/activate
jupyter lab
```

Then create a new notebook and paste:
```python
# Augmented ipydatagrid with React
import ipyreact
import ipydatagrid
from ipydatagrid import DataGrid
import pandas as pd

# Load sample data
df = pd.read_csv("tests/samples.csv")
grid = DataGrid(df, base_column_size=(6*16))
grid
```

## Development Workflow

### Run Linters
```bash
make lint
```

See `LINTING.md` for details.

### Run Tests
```bash
make test          # Run all pytest tests
make test-bdd      # Run behavioral tests (pytest-bdd)
make test-notebook # Run notebook cell tests (nbcelltests)
make lint-notebook # Lint notebook cells
```

### Build JupyterLab Extensions (Optional)
```bash
make build-lab     # Required for nbcelltests UI (stop JupyterLab first)
```

### Clean Build Artifacts
```bash
make clean
```

## Troubleshooting

### "ensurepip is not available"

**Ubuntu/Debian:**
```bash
sudo apt install python3.10-venv
# Replace 3.10 with your Python version
```

**Fedora/RHEL:**
```bash
sudo dnf install python3-pip
```

### "command not found: make"

**Ubuntu/Debian:**
```bash
sudo apt install build-essential
```

**macOS:**
```bash
xcode-select --install
```

**Windows:**
Use Git Bash or WSL, or run commands directly:
```bash
./scripts/lint.sh
```

### Virtual environment activation not persisting

Add to your shell profile (`~/.bashrc`, `~/.zshrc`):
```bash
# Auto-activate venv when entering project directory
cd() {
    builtin cd "$@"
    if [[ -f .venv/bin/activate ]]; then
        source .venv/bin/activate
    fi
}
```

### JupyterLab not opening

Check if running in venv:
```bash
which jupyter
# Should show: /path/to/datagrid-react/.venv/bin/jupyter
```

If not, activate venv first:
```bash
source .venv/bin/activate
```

### ImportError: No module named 'ipyreact'

Ensure you're in the virtual environment and dependencies are installed:
```bash
source .venv/bin/activate
make install
```

### Node.js optional dependencies failing

This is expected if you don't need dev tooling. The project works with Python only.

To install Node.js dependencies later:
```bash
nvm use  # if using nvm
npm install
```

## Next Steps

1. Read `README.md` for project goals and features
2. Review `TERMINOLOGY.md` for project-specific terminology
3. Check `LINTING.md` for code quality guidelines
4. Explore `tests/samples.csv` for example data structure
5. Review Gherkin scenarios in `README.md` for feature specifications

## Tech Stack

* **Runtime**: Python only (JupyterLab/JupyterLite)
* **Framework**: React via IPyReact
* **Data Grid**: ipydatagrid
* **Data**: pandas DataFrames
* **Dev Tools (Optional)**: Node.js for ESLint/Prettier

See `README.md` Tech Stack section for full details.

## Documentation

* `README.md` - Project overview and requirements
* `LINTING.md` - Linting and code quality
* `TERMINOLOGY.md` - Project terminology rules
* `GETTING_STARTED.md` - This file

## Getting Help

1. Check existing documentation
2. Run `./scripts/lint.sh --help` for linting help
3. Review GitLab issues
4. Check JupyterLab logs: `jupyter lab --debug`

## Platform-Specific Notes

### Ubuntu/Debian
* Requires `python3-venv` package
* May need `build-essential` for some Python packages

### macOS
* Python 3 includes venv by default
* May need Xcode Command Line Tools

### Windows
* Use Git Bash, PowerShell, or WSL
* Activate venv: `.venv\Scripts\activate`
* Consider using WSL for better compatibility

### JupyterLite (Browser-only)
* No Python installation needed on server
* Runs entirely in WebAssembly
* Perfect for data sovereignty requirements
* Deploy as static site