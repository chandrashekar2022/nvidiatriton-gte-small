# Fix: Token Missing Repository Write Permission

## Problem
Your token is valid and can read the repository, but it doesn't have **write (push)** permissions. This is why you're getting a 403 error.

## Solution: Create New Token with `repo` Scope

### Step 1: Go to Token Settings
1. Open: **https://github.com/settings/tokens**
2. Find your current token (or delete it if you want to create a fresh one)

### Step 2: Generate New Token
1. Click **"Generate new token"** → **"Generate new token (classic)"**

### Step 3: Configure Token (IMPORTANT!)
1. **Note**: Give it a name (e.g., "Triton Project - Full Access")
2. **Expiration**: Choose your preferred duration
3. **Select scopes**: ⚠️ **CRITICAL STEP**
   - ✅ **Check `repo`** - This gives full control of private repositories
   - The `repo` scope includes:
     - `repo:status`
     - `repo_deployment`
     - `public_repo`
     - `repo:invite`
     - `security_events`
   - **You MUST check the `repo` checkbox** for push access!

### Step 4: Generate and Use
1. Click **"Generate token"**
2. **Copy the token immediately**
3. Update your remote URL:
   ```bash
   ./setup_git_credentials.sh YOUR_NEW_TOKEN_HERE
   ```
4. Try pushing again:
   ```bash
   git push --set-upstream origin main
   ```

## Quick Check: Verify Token Has `repo` Scope

After creating the token, you can verify it has the right permissions by checking if you can access repository endpoints:

```bash
# This should work if token has repo scope
curl -H "Authorization: token YOUR_TOKEN" \
  https://api.github.com/repos/chandrashekar2022/nvidiatriton-gte-small
```

## Alternative: Use SSH Instead

If you continue having issues with tokens, you can switch to SSH:

1. Generate SSH key (if you don't have one):
   ```bash
   ssh-keygen -t ed25519 -C "your_email@example.com"
   ```

2. Add SSH key to GitHub:
   - Copy public key: `cat ~/.ssh/id_ed25519.pub`
   - Go to: https://github.com/settings/keys
   - Add new SSH key

3. Change remote to SSH:
   ```bash
   git remote set-url origin git@github.com:chandrashekar2022/nvidiatriton-gte-small.git
   ```

4. Push:
   ```bash
   git push --set-upstream origin main
   ```

## Current Issue Summary

- ✅ Token is valid (can authenticate)
- ✅ Token can read repository (can access via API)
- ❌ Token cannot write (missing `repo` scope)
- 🔧 **Fix**: Create new token with `repo` scope checked

