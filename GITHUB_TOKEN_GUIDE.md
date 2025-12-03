# How to Create a GitHub Personal Access Token

## Step-by-Step Instructions

### Step 1: Go to GitHub Settings
1. Open your web browser
2. Go to: **https://github.com/settings/tokens**
   - Or navigate: GitHub → Your Profile (top right) → Settings → Developer settings → Personal access tokens → Tokens (classic)

### Step 2: Generate New Token
1. Click **"Generate new token"** button
2. Select **"Generate new token (classic)"** (not fine-grained)

### Step 3: Configure Token
1. **Note**: Give it a descriptive name (e.g., "Triton Project" or "Chakri Repo")
2. **Expiration**: Choose how long it should last:
   - 30 days (default)
   - 60 days
   - 90 days
   - Custom (you can set a specific date)
   - No expiration (not recommended for security)

3. **Select scopes**: Check the boxes for permissions you need:
   - ✅ **`repo`** - Full control of private repositories
     - This includes: `repo:status`, `repo_deployment`, `public_repo`, `repo:invite`, `security_events`
   - For this project, you only need the **`repo`** scope

### Step 4: Generate and Copy
1. Scroll down and click **"Generate token"** button
2. **⚠️ IMPORTANT**: Copy the token immediately! 
   - It will look like: `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
   - You will NOT be able to see it again after you leave this page
   - If you lose it, you'll need to create a new one

### Step 5: Use the Token
Use the token with the setup script:
```bash
./setup_git_credentials.sh YOUR_TOKEN_HERE
```

Or directly:
```bash
git remote set-url origin https://chandra:YOUR_TOKEN_HERE@github.com/chandrashekar2022/nvidiatriton-gte-small.git
```

---

## Quick Links

- **Direct link to tokens page**: https://github.com/settings/tokens
- **GitHub documentation**: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token

---

## Security Best Practices

1. **Don't share your token** - Treat it like a password
2. **Use minimum required scopes** - Only check `repo` for this use case
3. **Set expiration** - Don't use "No expiration" unless necessary
4. **Revoke old tokens** - If you suspect it's compromised, revoke it and create a new one
5. **Token is stored in `.git/config`** - This file is local to your repository, but be careful if sharing the repo

---

## Troubleshooting

### "Token has expired"
- Create a new token and update the remote URL again

### "Bad credentials"
- Make sure you copied the entire token (starts with `ghp_`)
- Check that the `repo` scope is selected
- Verify the username is correct

### "Permission denied"
- Ensure the token has `repo` scope
- Make sure you have push access to the repository

---

## Alternative: Using GitHub CLI

If you have GitHub CLI installed, you can authenticate with:
```bash
gh auth login
```

Then you can push without needing to set up the token manually.

