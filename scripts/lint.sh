#!/bin/bash
# Comprehensive linting wrapper for datagrid-react project
# Syncs terminology files and runs all configured linters

# Show help
if [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    cat << EOF
Datagrid React Linting Tool

USAGE:
    ./scripts/lint.sh [OPTIONS]

OPTIONS:
    -h, --help      Show this help message

DESCRIPTION:
    Runs all linters and checks for the datagrid-react project:
    
    1. Syncs TERMINOLOGY.md to Vale vocab files
    2. Checks for ambiguous "cell" usage in code and docs
    3. Runs Vale (prose linting)
    4. Runs Python linters (Ruff/Flake8)
    5. Runs JavaScript linters (ESLint)
    6. Runs CSS linters (Stylelint)
    7. Validates Gherkin syntax

    See LINTING.md for detailed documentation.

EXAMPLES:
    ./scripts/lint.sh           # Run all checks
    make lint                   # Same as above (if using Makefile)

EXIT CODES:
    0 - All checks passed
    1 - One or more checks failed

EOF
    exit 0
fi

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

# Directories to exclude from all linting
EXCLUDE_DIRS=".venv venv node_modules threads"

# Build find -not -path arguments from EXCLUDE_DIRS
FIND_EXCLUDES=()
for _dir in $EXCLUDE_DIRS; do
    FIND_EXCLUDES+=(-not -path "./$_dir/*")
done

# Build grep --exclude-dir arguments from EXCLUDE_DIRS
GREP_EXCLUDES=""
for _dir in $EXCLUDE_DIRS; do
    GREP_EXCLUDES="$GREP_EXCLUDES --exclude-dir=$_dir"
done

# Build flake8 --exclude argument from EXCLUDE_DIRS (comma-separated)
FLAKE8_EXCLUDES=$(echo $EXCLUDE_DIRS | tr ' ' ',')

echo -e "${BLUE}=== Datagrid React Linting ===${NC}"
echo ""

# Track overall status
LINT_FAILED=0

# Function to run a linter and track results
run_linter() {
    local name="$1"
    local command="$2"
    
    echo -e "${BLUE}Running $name...${NC}"
    if eval "$command"; then
        echo -e "${GREEN}✓ $name passed${NC}"
    else
        echo -e "${RED}✗ $name failed${NC}"
        LINT_FAILED=1
    fi
    echo ""
}

# Step 1: Sync terminology files
echo -e "${BLUE}Syncing terminology files...${NC}"

# Create Vale vocab directory if it doesn't exist
mkdir -p .vale/styles/Vocab/datagrid

# Extract forbidden terms from TERMINOLOGY.md if it exists
if [ -f "TERMINOLOGY.md" ]; then
    # Simple extraction: look for lines with "❌" and extract quoted terms
    grep "❌.*\".*\"" TERMINOLOGY.md | sed -n 's/.*"\([^"]*\)".*/\1/p' > .vale/styles/Vocab/datagrid/reject.txt || true
    
    # Extract allowed terms: look for lines with "✅" or backticks
    sed -n '/^## Allowed Terms/,/^## /p' TERMINOLOGY.md | grep -E "✅|\`" | sed -n 's/[^`]*`\([^`]*\)`.*/\1/p' > .vale/styles/Vocab/datagrid/accept.txt || true
    
    echo -e "${GREEN}✓ Terminology synced to Vale vocab${NC}"
else
    echo -e "${YELLOW}⚠ TERMINOLOGY.md not found, skipping sync${NC}"
fi
echo ""

# Step 2: Check for ambiguous "cell" in code strings
echo -e "${BLUE}Checking for ambiguous 'cell' in code...${NC}"

AMBIGUOUS_FOUND=0

# Check Python strings
if find . -name "*.py" "${FIND_EXCLUDES[@]}" \
    | xargs grep -n '"[^"]*\bcell\b[^"]*"' 2>/dev/null \
    | grep -v 'grid cell\|grid-cell'; then
    echo -e "${RED}✗ Found ambiguous 'cell' in Python strings${NC}"
    AMBIGUOUS_FOUND=1
fi

# Check JavaScript/TypeScript strings
if find . \( -name "*.js" -o -name "*.ts" \) "${FIND_EXCLUDES[@]}" | xargs grep -n "['\"'][^'\"]*\bcell\b[^'\"]*['\"']" 2>/dev/null | grep -v 'grid cell\|notebook cell'; then
    echo -e "${RED}✗ Found ambiguous 'cell' in JavaScript strings${NC}"
    AMBIGUOUS_FOUND=1
fi

# Check markdown
if find . -name "*.md" "${FIND_EXCLUDES[@]}" \
        -not -name "TERMINOLOGY.md" -not -name "LINTING.md" \
    | xargs grep -n '\bcell\b' 2>/dev/null \
    | grep -v 'grid cell\|grid-cell\|notebook cell\|table.*cell\|~~.*cell.*~~'; then
    echo -e "${RED}✗ Found ambiguous 'cell' in markdown${NC}"
    AMBIGUOUS_FOUND=1
fi

if [ $AMBIGUOUS_FOUND -eq 0 ]; then
    echo -e "${GREEN}✓ No ambiguous 'cell' usage found${NC}"
else
    echo -e "${YELLOW}Note: Use 'grid cell' or 'notebook cell' instead of just 'cell'${NC}"
    LINT_FAILED=1
fi
echo ""

# Step 3: Run Vale (if installed)
if command -v vale &> /dev/null; then
    run_linter "Vale (prose)" "vale --config=.vale.ini ."
else
    echo -e "${YELLOW}⚠ Vale not installed, skipping prose linting${NC}"
    echo -e "  Install: ${BLUE}brew install vale${NC} or ${BLUE}pip install vale${NC}"
    echo ""
fi

# Step 4: Run Python linters (if Python files exist)
if find . -name "*.py" "${FIND_EXCLUDES[@]}" | grep -q .; then
    if command -v ruff &> /dev/null; then
        run_linter "Ruff (Python)" "ruff check ."
    elif command -v flake8 &> /dev/null; then
        run_linter "Flake8 (Python)" "flake8 . --exclude=$FLAKE8_EXCLUDES"
    else
        echo -e "${YELLOW}⚠ No Python linter installed (ruff/flake8), skipping${NC}"
        echo ""
    fi
fi

# Step 5: Run JavaScript linters (if JS files exist)
if find . \( -name "*.js" -o -name "*.ts" \) "${FIND_EXCLUDES[@]}" | grep -q .; then
    if [ -f "package.json" ]; then
        if command -v npm &> /dev/null && grep -q '"lint"' package.json; then
            run_linter "ESLint (JavaScript)" "npm run lint"
        else
            echo -e "${YELLOW}⚠ No lint script in package.json, skipping JS linting${NC}"
            echo ""
        fi
    fi
fi

# Step 6: Run CSS linters (if CSS files exist)
if find . \( -name "*.css" -o -name "*.html" \) "${FIND_EXCLUDES[@]}" | grep -q .; then
    if command -v stylelint &> /dev/null; then
        run_linter "Stylelint (CSS)" "stylelint '**/*.css' '**/*.html'"
    else
        echo -e "${YELLOW}⚠ Stylelint not installed, skipping CSS linting${NC}"
        echo ""
    fi
fi

# Step 7: Check Gherkin syntax
# Note: No standard linter exists for Markdown with embedded Gherkin (MDG)
# This grep-based approach validates basic keyword usage in scenarios
# https://github.com/cucumber/gherkin/blob/main/MARKDOWN_WITH_GHERKIN.md
if grep -r "Scenario:" . --include="*.md" $GREP_EXCLUDES &> /dev/null; then
    echo -e "${BLUE}Checking Gherkin syntax...${NC}"
    
    GHERKIN_ERRORS=0
    
    # Check for proper Given/When/Then/And keywords
    if grep -r "Scenario:" . --include="*.md" $GREP_EXCLUDES -A 10 | grep "^\s*\*\s*[^G|W|T|A]" | grep -v "Scenario:\|Tasks"; then
        echo -e "${RED}✗ Found Gherkin steps without Given/When/Then/And${NC}"
        GHERKIN_ERRORS=1
    fi
    
    if [ $GHERKIN_ERRORS -eq 0 ]; then
        echo -e "${GREEN}✓ Gherkin syntax looks good${NC}"
    else
        LINT_FAILED=1
    fi
    echo ""
fi

# Step 8: Validate YAML (if yamllint installed)
if command -v yamllint &> /dev/null; then
    if find . -name "*.yml" -o -name "*.yaml" "${FIND_EXCLUDES[@]}" | grep -q .; then
        run_linter "yamllint (YAML)" "yamllint .gitlab-ci.yml"
    fi
else
    echo -e "${YELLOW}⚠ yamllint not installed, skipping YAML linting${NC}"
    echo -e "  Install: ${BLUE}pip install yamllint${NC}"
    echo ""
fi

# Final summary
echo -e "${BLUE}=== Linting Summary ===${NC}"
if [ $LINT_FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    exit 0
else
    echo -e "${RED}✗ Some checks failed${NC}"
    exit 1
fi
