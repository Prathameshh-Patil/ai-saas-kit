#!/usr/bin/env bash

# Exit immediately if a command exits with a non-zero status
set -e

echo "🚀 Starting 'Antigravity' Repository Repair & Verification..."
echo "--------------------------------------------------------"

# 1. PURGE UNWANTED FILES FROM GIT INDEX
echo "🧹 Step 1: Purging system junk and temporary hash files..."
FILES_TO_REMOVE=(
    ".!4448!.DS_Store"
    "0bc1c6d0390d"
    "3a1883e6bd32"
    "6736a7787d06"
)

for file in "${FILES_TO_REMOVE[@]}"; do
    if [ -f "$file" ] || [ -d "$file" ]; then
        echo "Removing tracker for: $file"
        git rm --cached -r "$file" --ignore-unmatch > /dev/null 2>&1
        rm -rf "$file"
    fi
done

# 2. ENSURE GITIGNORE IS ROBUST
echo "📝 Step 2: Updating .gitignore rules..."
if ! grep -q ".DS_Store" .gitignore; then
    echo -e "\n# macOS System Files\n.DS_Store\n**/.DS_Store" >> .gitignore
fi

# 3. VALIDATE CONFIGURATION FILES
echo "🔍 Step 3: Checking pyproject.toml syntax..."
if [ -f "backend/pyproject.toml" ]; then
    python3 -c "import tomllib; tomllib.load(open('backend/pyproject.toml', 'rb'))" 2>/dev/null || \
    python3 -c "import tomli; tomli.load(open('backend/pyproject.toml', 'rb'))" 2>/dev/null || \
    echo "⚠️ Warning: Could not parse TOML. Ensure python3 has toml parsing capabilities or check pyproject.toml manually."
else
    echo "❌ Error: backend/pyproject.toml not found!"
    exit 1
fi

# 4. RUN LINTING & SYNTAX CHECKS
echo "🧼 Step 4: Running local Python linters/syntax checks..."
cd backend

if command -v ruff &> /dev/null; then
    echo "Running Ruff syntax verification..."
    ruff check . || { echo "❌ Linting failed! Fix errors in code before pushing."; exit 1; }
elif command -v poetry &> /dev/null && [ -f "poetry.lock" ]; then
    poetry run ruff check . || poetry run flake8 . || { echo "❌ Linting failed!"; exit 1; }
else
    echo "Checking python syntax directly..."
    python3 -m compileall . > /dev/null || { echo "❌ Python syntax compilation failed!"; exit 1; }
fi

# 5. TEST COLLECTION CHECK
echo "🧪 Step 5: Verifying test suite execution setup..."
if command -v poetry &> /dev/null && [ -f "poetry.lock" ]; then
    poetry run pytest --co > /dev/null || { echo "❌ Pytest cannot collect tests. Check backend/tests/conftest.py"; exit 1; }
else
    python3 -m pytest --co > /dev/null || { echo "❌ Pytest collection failed!"; exit 1; }
fi

cd ..

echo "--------------------------------------------------------"
echo "✅ Everything looks green locally! Run your git commit and push."
