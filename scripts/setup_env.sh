#!/bin/bash

set -euo pipefail

echo "📦 Checking for uv..."
if command -v uv &> /dev/null; then
    echo "  ✓ uv already installed ($(uv --version))"
else
    echo "  📥 uv not found; installing it for $(uname -s) $(uname -m)..."
    if command -v curl &> /dev/null; then
        curl -LsSf https://astral.sh/uv/install.sh | sh
    elif command -v wget &> /dev/null; then
        wget -qO- https://astral.sh/uv/install.sh | sh
    else
        echo "❌ Neither curl nor wget is installed; install one of them and re-run."
        exit 1
    fi
    export PATH="${XDG_BIN_HOME:-$HOME/.local/bin}:$PATH"
    if ! command -v uv &> /dev/null; then
        echo "❌ uv was installed but is not on PATH; open a new terminal and re-run."
        exit 1
    fi
    echo "  ✓ $(uv --version) installed"
fi

echo "🚀 Installing Python and all dependencies into .venv..."
uv sync --managed-python
echo "✅ Environment created."

echo "🔌 Installing VS Code extensions..."
bash "$(dirname "$0")/install_extensions.sh" || echo "⚠️  Extension install failed; continue and install them from the VS Code UI."

echo "🤖 Installing Claude Code CLI..."
if command -v claude &> /dev/null; then
    echo "  ✓ Claude Code already installed"
else
    curl -fsSL https://claude.ai/install.sh | bash \
        || echo "⚠️  Claude Code install failed; install it manually."
fi

echo "🛠️ Setting up pre-commit..."
uv run pre-commit install
echo "✅ Pre-commit setup completed."

if uv run pre-commit run --all-files; then
    echo "✅ Pre-commit checks passed."
else
    echo "⚠️ Pre-commit checks failed; review the output above."
fi

echo "🧹 Cleaning uv & pre-commit caches..."
uv cache clean
uv run pre-commit clean
echo "✨ Cleanup done."
