# GitHub Setup Guide

This guide will help you prepare and push this project to GitHub.

## Pre-Push Checklist

Before pushing to GitHub, make sure to:

- [ ] Update placeholder usernames in files (see below)
- [ ] Review and customize configuration files
- [ ] Test the project locally
- [ ] Review all documentation
- [ ] Ensure no sensitive data is committed

## Step 1: Update Placeholder Usernames

Replace `YOUR_USERNAME` with your actual GitHub username in these files:

1. **README.md** - Badge URLs (line 3)
2. **.github/ISSUE_TEMPLATE/config.yml** - Security advisory URL
3. **SECURITY.md** - Security contact email
4. **setup.py** - Author information
5. **CHANGELOG.md** - Repository URLs

### Quick Find & Replace

```bash
# On Linux/Mac
find . -type f -name "*.md" -o -name "*.yml" -o -name "*.py" | xargs sed -i 's/YOUR_USERNAME/your-actual-username/g'

# On Windows (PowerShell)
Get-ChildItem -Recurse -Include *.md,*.yml,*.py | ForEach-Object {
    (Get-Content $_.FullName) -replace 'YOUR_USERNAME', 'your-actual-username' | Set-Content $_.FullName
}
```

## Step 2: Initialize Git Repository

```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Hybrid Post-Quantum Encryption Layer"

# Add remote (replace with your repository URL)
git remote add origin https://github.com/YOUR_USERNAME/hybrid-pq-encryption.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Configure GitHub Repository Settings

After creating the repository on GitHub:

1. **Go to Settings** → **General**
   - Enable Issues
   - Enable Discussions (optional)
   - Enable Wiki (optional)

2. **Go to Settings** → **Secrets and variables** → **Actions**
   - Add `DOCKER_USERNAME` and `DOCKER_PASSWORD` (for Docker builds)
   - Add `PYPI_API_TOKEN` (for PyPI releases, optional)

3. **Go to Settings** → **Code security and analysis**
   - Enable Dependabot alerts
   - Enable Code scanning (CodeQL will run automatically)

4. **Go to Settings** → **Pages** (optional)
   - Enable GitHub Pages for documentation

## Step 4: Set Up Branch Protection (Recommended)

1. **Go to Settings** → **Branches**
2. **Add rule** for `main` branch:
   - ✅ Require pull request reviews
   - ✅ Require status checks to pass
   - ✅ Require branches to be up to date
   - ✅ Include administrators

## Step 5: Create Initial Release

```bash
# Tag the initial release
git tag -a v1.0.0 -m "Initial release"
git push origin v1.0.0
```

This will trigger the release workflow (if configured).

## Step 6: Verify Everything Works

1. **Check GitHub Actions**
   - Go to Actions tab
   - Verify CI workflow runs successfully

2. **Test Issues**
   - Create a test issue using the template
   - Verify it appears correctly

3. **Test Pull Requests**
   - Create a test PR
   - Verify the template appears

## Step 7: Customize (Optional)

### Update Badges

Edit README.md to add more badges:
- Coverage badges (Codecov)
- PyPI version badge
- Docker image badges

### Add Topics

On GitHub repository page, add topics:
- `post-quantum-cryptography`
- `iot-security`
- `quantum-safe`
- `cryptography`
- `python`
- `iot`
- `cloud-security`

### Add Description

Add a concise description:
"Hybrid post-quantum encryption for IoT and cloud devices - combining classical and quantum-resistant cryptography"

## Step 8: Documentation Site (Optional)

If you want to host documentation:

1. Enable GitHub Pages
2. Use a documentation generator (MkDocs, Sphinx, etc.)
3. Set up a workflow to build and deploy docs

## Troubleshooting

### GitHub Actions Not Running

- Check repository settings → Actions → Allow all actions
- Verify workflow files are in `.github/workflows/`

### Badges Not Showing

- Wait a few minutes after first push
- Verify the repository is public (or you're logged in)
- Check badge URLs match your repository

### Docker Build Fails

- Ensure Docker Hub credentials are set in Secrets
- Check Dockerfile paths are correct
- Verify docker-compose.yml syntax

## Next Steps

After pushing to GitHub:

1. **Share the repository** with collaborators
2. **Set up monitoring** for issues and PRs
3. **Create milestones** for project planning
4. **Add project board** for task management
5. **Write blog post** or announcement (optional)

## Repository Structure for GitHub

Your repository should look like this:

```
hybrid-pq-encryption/
├── .github/
│   ├── workflows/          # CI/CD workflows
│   ├── ISSUE_TEMPLATE/     # Issue templates
│   ├── dependabot.yml      # Dependency updates
│   ├── FUNDING.yml         # Sponsorship info
│   └── pull_request_template.md
├── benchmarks/
├── certificates/
├── cloud_gateway/
├── crypto/
├── docker/
├── docs/
├── iot_client/
├── k8s/
├── monitoring/
├── scripts/
├── tests/
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── Makefile
├── PROJECT_SUMMARY.md
├── QUICKSTART.md
├── README.md
├── SECURITY.md
├── requirements.txt
└── setup.py
```

## Support

If you encounter issues:

1. Check GitHub documentation
2. Review workflow logs in Actions tab
3. Check repository settings
4. Open an issue (if repository is public)

Happy coding! 🚀

