#!/bin/bash
# Install external SBOM tools
# Note: This script provides installation guidance for various environments

set -e

echo "📦 SBOM Tool Installation Guide"
echo "================================"
echo ""

INSTALL_DIR="${1:-$HOME/.local/bin}"

cat <<EOF
This script provides installation instructions for SBOM tools:
- Syft: SBOM generation
- Trivy: Vulnerability scanning and SBOM generation
- Grype: Vulnerability scanning
- Hoppr: SBOM validation
- CycloneDX-CLI: SBOM manipulation

Installation methods vary by environment:

1. Linux (Debian/Ubuntu):
   curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh | sh -s -- -b $INSTALL_DIR
   curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b $INSTALL_DIR
   
2. Using package managers:
   # Homebrew (macOS/Linux)
   brew install syft grype

3. Container-based (recommended for CI/CD):
   docker pull anchore/syft
   docker pull anchore/grype
   docker pull aquasec/trivy

Current status:
EOF

echo ""
echo "Checking tool availability..."

for tool in syft trivy grype hoppr cyclonedx-cli; do
    if command -v $tool &> /dev/null; then
        version=$($tool --version 2>&1 | head -n 1)
        echo "  ✓ $tool: $version"
    else
        echo "  ✗ $tool: not installed"
    fi
done

echo ""
echo "For this demonstration, the SBOM generator will work without external tools"
echo "using built-in parsers and simulated scanning. For production use, install"
echo "the actual tools for comprehensive SBOM generation and vulnerability scanning."
