# Pre-Commit Checklist for Longitudinal Journey

## Before Your First GitHub Push

### 1. ✅ Sensitive Information Check
- [ ] `.env` file is in `.gitignore` (already done ✅)
- [ ] No hardcoded passwords in code
- [ ] No API keys in code
- [ ] No patient data in the repository
- [ ] Database credentials are environment variables

### 2. ✅ Clean Up Files
- [ ] Remove any `.pyc` files (handled by .gitignore ✅)
- [ ] Remove `__pycache__` directories (handled by .gitignore ✅)
- [ ] Remove `.DS_Store` files (handled by .gitignore ✅)
- [ ] Remove large data files from `/data/synthea/`

### 3. ✅ Documentation
- [ ] README.md is up to date
- [ ] API documentation is current
- [ ] Setup instructions are clear
- [ ] Dependencies in requirements.txt are accurate

### 4. ✅ Compliance Considerations (IEC 62304)
- [ ] No real patient data
- [ ] Synthetic data only (Synthea)
- [ ] Clear documentation about data sources
- [ ] Version control established

### 5. ✅ Repository Settings on GitHub
When creating your repository:
- Repository name: `longitudinal_journey` or `longitudinal-journey`
- Description: "Clinical Data Intelligence Platform for Lung Cancer Research - IEC 62304 Compliant"
- Visibility: **Private** (recommended for medical device software)
- Don't initialize with README (you already have one)
- License: Consider MIT or Apache 2.0 for open source, or keep private

### 6. ✅ Required Files Present
- [x] `.gitignore` - Configured
- [x] `README.md` - Present
- [x] `requirements.txt` - Present
- [x] `Dockerfile` - Present
- [x] `docker-compose.yml` - Present
- [ ] `LICENSE` - Add if making public
- [x] `.env.example` - Present

### 7. ✅ Security Recommendations
- [ ] Enable 2FA on your GitHub account
- [ ] Use Personal Access Token (not password) for HTTPS
- [ ] Consider using SSH keys instead of HTTPS
- [ ] Enable branch protection on `main` branch after first push
- [ ] Require pull request reviews (if team project)

### 8. ✅ Quick Commands Reference

```bash
# First time setup
git init
git add .
git commit -m "Initial commit: Longitudinal Journey Clinical Data Platform"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/longitudinal_journey.git
git push -u origin main

# Future commits
git add .
git commit -m "Your descriptive commit message"
git push

# Check what will be committed
git status
git diff --staged

# See what files are tracked
git ls-files
```

### 9. ✅ Personal Access Token Setup (for HTTPS)
1. Go to https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Give it a name: "Longitudinal Journey Push"
4. Select scopes:
   - ✅ repo (all)
   - ✅ workflow (if using GitHub Actions)
5. Generate token and save it securely
6. Use this token as your password when pushing

### 10. ✅ Alternative: SSH Key Setup (Recommended)
```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"

# Start ssh-agent
eval "$(ssh-agent -s)"

# Add SSH key
ssh-add ~/.ssh/id_ed25519

# Copy public key to clipboard (macOS)
pbcopy < ~/.ssh/id_ed25519.pub

# Add to GitHub: Settings → SSH and GPG keys → New SSH key
# Then use SSH URL: git@github.com:YOUR_USERNAME/longitudinal_journey.git
```

## Important Notes for Medical Device Software

Since this is IEC 62304 compliant software:

1. **Version Control is Mandatory**: This git commit establishes your version control baseline
2. **Change Control**: All future changes should have meaningful commit messages
3. **Traceability**: Consider using commit message prefixes:
   - `FEAT:` New feature
   - `FIX:` Bug fix
   - `DOC:` Documentation update
   - `TEST:` Testing updates
   - `REQ:` Requirements change
   - `REFACTOR:` Code refactoring

4. **Tagged Releases**: Use semantic versioning for releases
   ```bash
   git tag -a v0.1.0 -m "Initial proof of concept release"
   git push origin v0.1.0
   ```

## Ready to Push?

Run the setup script:
```bash
chmod +x git_setup.sh
./git_setup.sh
```

Or follow the manual steps in section 8 above.
