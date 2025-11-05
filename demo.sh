#!/bin/bash
# Demonstration script for SBOM Generator

set -e

echo "🚀 SBOM Generator Demonstration"
echo "================================"
echo ""

# Step 1: Build example application
echo "Step 1: Building example C/C++ application"
echo "-------------------------------------------"
cd src/example_app
make clean
make
echo "✓ Build complete"
echo ""

# Run the example application
echo "Running example application:"
./build/example_app
echo ""
cd ../..

# Step 2: Generate keys
echo "Step 2: Generating PKI keys for signing"
echo "----------------------------------------"
bash scripts/generate_keys.sh keys RSA-3072
echo ""

# Step 3: Run complete SBOM pipeline
echo "Step 3: Running complete SBOM pipeline"
echo "---------------------------------------"
python -m src.sbom_generator.main pipeline --project src/example_app --output-dir artifacts
echo ""

# Step 4: Display results
echo "📊 Results Summary"
echo "=================="
echo ""

if [ -f "artifacts/sbom.json" ]; then
    echo "✓ SBOM generated: artifacts/sbom.json"
    component_count=$(python -c "import json; data=json.load(open('artifacts/sbom.json')); print(len(data.get('components', [])))")
    echo "  Components: $component_count"
fi

if [ -f "artifacts/vulnerability-report.json" ]; then
    echo "✓ Vulnerability report: artifacts/vulnerability-report.json"
fi

echo ""
echo "🎉 Demonstration complete!"
echo ""
echo "Generated artifacts:"
ls -lh artifacts/
echo ""
echo "Next steps:"
echo "  - Review the SBOM: cat artifacts/sbom.json | jq ."
echo "  - Check vulnerabilities: cat artifacts/vulnerability-report.json | jq ."
echo "  - Integrate with your CI/CD using .gitlab-ci.yml"
