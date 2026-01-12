#!/bin/bash

# Git Setup Script for Longitudinal Journey
# This script will help you push your code to GitHub for the first time

echo "================================================"
echo "Git Setup for Longitudinal Journey"
echo "================================================"
echo ""

# Function to check if command was successful
check_status() {
    if [ $? -eq 0 ]; then
        echo "✅ Success: $1"
    else
        echo "❌ Failed: $1"
        exit 1
    fi
}

# 1. Check if git is installed
echo "1. Checking git installation..."
git --version
check_status "Git is installed"
echo ""

# 2. Initialize git if not already initialized
echo "2. Initializing git repository..."
if [ ! -d .git ]; then
    git init
    check_status "Git repository initialized"
else
    echo "✅ Git repository already initialized"
fi
echo ""

# 3. Configure git user (if not already configured)
echo "3. Checking git configuration..."
if [ -z "$(git config user.name)" ]; then
    echo "Please enter your GitHub username:"
    read username
    git config user.name "$username"
    check_status "Git username configured"
else
    echo "✅ Git username already configured: $(git config user.name)"
fi

if [ -z "$(git config user.email)" ]; then
    echo "Please enter your GitHub email:"
    read email
    git config user.email "$email"
    check_status "Git email configured"
else
    echo "✅ Git email already configured: $(git config user.email)"
fi
echo ""

# 4. Create initial commit
echo "4. Preparing files for commit..."
echo ""
echo "Files that will be tracked (not in .gitignore):"
git add -A --dry-run | head -20
echo ""
echo "Do you want to add all files? (y/n)"
read add_all

if [ "$add_all" = "y" ]; then
    git add -A
    check_status "Files added to staging"
else
    echo "Please manually add files using: git add <filename>"
    echo "Then run this script again or continue manually"
    exit 0
fi
echo ""

# 5. Check status
echo "5. Current git status:"
git status --short | head -20
echo ""

# 6. Create commit
echo "6. Creating initial commit..."
echo "Enter commit message (or press Enter for default):"
read commit_msg
if [ -z "$commit_msg" ]; then
    commit_msg="Initial commit: Longitudinal Journey - Clinical Data Intelligence Platform for Lung Cancer Research"
fi
git commit -m "$commit_msg"
check_status "Initial commit created"
echo ""

# 7. Set up GitHub remote
echo "7. Setting up GitHub remote..."
echo ""
echo "Have you created a repository on GitHub? (y/n)"
read repo_created

if [ "$repo_created" = "n" ]; then
    echo ""
    echo "Please follow these steps to create a repository on GitHub:"
    echo "1. Go to https://github.com/new"
    echo "2. Repository name: longitudinal_journey"
    echo "3. Description: Clinical Data Intelligence Platform for Lung Cancer Research"
    echo "4. Choose: Private (if you want to keep it private)"
    echo "5. DON'T initialize with README, .gitignore, or license (we already have these)"
    echo "6. Click 'Create repository'"
    echo ""
    echo "After creating, run this script again and answer 'y'"
    exit 0
fi

# Check if remote already exists
if git remote | grep -q "origin"; then
    echo "✅ Remote 'origin' already exists: $(git remote get-url origin)"
    echo "Do you want to change it? (y/n)"
    read change_remote
    if [ "$change_remote" = "y" ]; then
        git remote remove origin
        echo "Enter your GitHub repository URL (e.g., https://github.com/yourusername/longitudinal_journey.git):"
        read repo_url
        git remote add origin "$repo_url"
        check_status "Remote updated"
    fi
else
    echo "Enter your GitHub repository URL:"
    echo "(Format: https://github.com/yourusername/longitudinal_journey.git)"
    read repo_url
    git remote add origin "$repo_url"
    check_status "Remote added"
fi
echo ""

# 8. Push to GitHub
echo "8. Pushing to GitHub..."
echo "This is your first push. You may be prompted for your GitHub credentials."
echo ""
echo "Note: If using HTTPS, you'll need a Personal Access Token (not your password)"
echo "Create one at: https://github.com/settings/tokens"
echo ""
echo "Ready to push? (y/n)"
read ready_push

if [ "$ready_push" = "y" ]; then
    git branch -M main
    git push -u origin main
    check_status "Code pushed to GitHub"
else
    echo ""
    echo "To push manually later, run:"
    echo "  git push -u origin main"
fi

echo ""
echo "================================================"
echo "Git setup complete!"
echo "================================================"
echo ""
echo "Your repository is now on GitHub!"
echo "Next steps:"
echo "1. Visit your repository on GitHub"
echo "2. Add a LICENSE file if needed"
echo "3. Update README.md with any additional information"
echo "4. Consider setting up branch protection rules"
echo "5. Add collaborators if working with a team"
echo ""
echo "For future commits:"
echo "  git add ."
echo "  git commit -m 'Your commit message'"
echo "  git push"
echo ""
