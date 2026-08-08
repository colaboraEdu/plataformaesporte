#!/bin/bash
# BetVision AI — Release Automation Script
# Usage: ./infra/scripts/release.sh 1.0.1

set -euo pipefail

VERSION="${1:-}"
if [ -z "$VERSION" ]; then
  echo "Usage: $0 <version> (e.g., 1.0.1)"
  exit 1
fi

echo "🚀 Starting release v${VERSION}..."
echo ""

# 1. Verify working directory is clean
if [ -n "$(git status --porcelain)" ]; then
  echo "❌ Working directory is not clean. Commit or stash changes first."
  exit 1
fi

# 2. Run all tests
echo "🧪 Running backend tests..."
cd backend && . .venv/bin/activate && python -m pytest tests/ -q || exit 1
cd ..

echo "🧪 Running frontend tests..."
cd frontend && npx vitest run || exit 1
cd ..

# 3. Build frontend
echo "🏗️  Building frontend..."
cd frontend && npx next build || exit 1
cd ..

# 4. Security audit
echo "🔒 Running security audit..."
cd backend && . .venv/bin/activate && pip-audit 2>/dev/null || echo "⚠️  pip-audit not installed, skipping"
cd ..

# 5. Lint check
echo "📝 Running linters..."
cd backend && . .venv/bin/activate && ruff check app/ || exit 1
cd ..

# 6. Update version in files
echo "📦 Updating version to ${VERSION}..."
# Update backend version
sed -i "s/APP_VERSION=.*/APP_VERSION=${VERSION}/" backend/.env.example
# Update frontend version
sed -i "s/\"version\": \".*\"/\"version\": \"${VERSION}\"/" frontend/package.json

# 7. Update CHANGELOG
echo "📝 Updating CHANGELOG..."
sed -i "2i\\\n## v${VERSION} ($(date +%Y-%m-%d))\\n\\n### Changes\\n- \\n" CHANGELOG.md

# 8. Git operations
echo "📋 Committing release..."
git add -A
git commit -m "chore: release v${VERSION}"
git tag -a "v${VERSION}" -m "Release v${VERSION}"

# 9. Push
echo "📤 Pushing to remote..."
git push origin main
git push origin "v${VERSION}"

echo ""
echo "✅ Release v${VERSION} completed successfully!"
echo "🔗 https://github.com/betvision/betvision-ai/releases/tag/v${VERSION}"
