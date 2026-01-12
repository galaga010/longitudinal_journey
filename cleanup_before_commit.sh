#!/bin/bash

# Pre-commit cleanup script for Longitudinal Journey
echo "🧹 Cleaning up before git commit..."

# Remove Python cache files
echo "Removing Python cache files..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete 2>/dev/null
find . -type f -name "*.pyo" -delete 2>/dev/null
find . -type f -name "*.pyd" -delete 2>/dev/null
find . -type f -name ".DS_Store" -delete 2>/dev/null

# Check for large files
echo ""
echo "Checking for large files (>50MB)..."
find . -type f -size +50M -not -path "./.git/*" -not -path "./venv/*" -not -path "./.venv/*" | while read file; do
    echo "⚠️  Large file detected: $file ($(du -h "$file" | cut -f1))"
done

# Check for sensitive patterns
echo ""
echo "Checking for potential sensitive information..."
echo "(This is just a basic check, please review manually)"

# Look for common credential patterns (excluding .env files which should be gitignored)
grep -r "password\s*=\s*['\"]" --exclude-dir=.git --exclude-dir=venv --exclude-dir=.venv --exclude="*.pyc" --exclude=".env*" . 2>/dev/null | grep -v "#" | head -5
grep -r "api_key\s*=\s*['\"]" --exclude-dir=.git --exclude-dir=venv --exclude-dir=.venv --exclude="*.pyc" --exclude=".env*" . 2>/dev/null | grep -v "#" | head -5
grep -r "secret\s*=\s*['\"]" --exclude-dir=.git --exclude-dir=venv --exclude-dir=.venv --exclude="*.pyc" --exclude=".env*" . 2>/dev/null | grep -v "#" | head -5

# Check if .env is properly ignored
if [ -f .env ]; then
    if git check-ignore .env > /dev/null 2>&1; then
        echo "✅ .env file is properly ignored by git"
    else
        echo "⚠️  WARNING: .env file is NOT being ignored! Add it to .gitignore"
    fi
fi

# Summary
echo ""
echo "================================================"
echo "Pre-commit cleanup complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Review any warnings above"
echo "2. Run: chmod +x git_setup.sh"
echo "3. Run: ./git_setup.sh"
echo ""
echo "Or manually:"
echo "  git init"
echo "  git add ."
echo "  git commit -m 'Initial commit'"
echo "  git remote add origin <your-github-url>"
echo "  git push -u origin main"
echo ""
