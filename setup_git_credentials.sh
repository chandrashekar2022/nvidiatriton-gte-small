#!/bin/bash
# Script to set up git remote with credentials for this repository only

if [ -z "$1" ]; then
    echo "Usage: ./setup_git_credentials.sh YOUR_GITHUB_ACCESS_TOKEN"
    echo ""
    echo "This will update the git remote URL to include credentials inline."
    echo "Your token will be stored in .git/config (visible but only for this repo)."
    echo ""
    echo "To create a GitHub access token:"
    echo "1. Go to https://github.com/settings/tokens"
    echo "2. Generate new token (classic)"
    echo "3. Select 'repo' scope"
    echo "4. Copy the token and use it here"
    exit 1
fi

TOKEN=$1
USERNAME="chandrashekar2022"

echo "Updating git remote URL with credentials..."
git remote set-url origin "https://${USERNAME}:${TOKEN}@github.com/chandrashekar2022/nvidiatriton-gte-small.git"

echo ""
echo "✓ Remote URL updated successfully!"
echo ""
echo "You can now push with:"
echo "  git push --set-upstream origin main"
echo ""
echo "To verify the remote URL (without showing token):"
echo "  git remote get-url origin | sed 's/:[^@]*@/:***@/'"

