# SBOM Generator for C/C++ Applications

A comprehensive Software Bill of Materials (SBOM) generation, signing, and validation toolchain for C/C++ applications.

## Features

- **Multi-Tool Integration**: Combines CycloneDX-CLI, Syft, Trivy, Hoppr, Distro2SBOM, and Grype
- **Custom Component Tracking**: Supports CSV, JSON, and XML metadata formats
- **PKI-Based Signing**: OpenSSL-based signing infrastructure with CNSA 1.0 compliant algorithms
- **NTIA Validation**: Validates SBOMs against NTIA minimum elements using Hoppr when available
- **Vulnerability Scanning**: Integrated Grype scanning with detailed reports
- **GitLab CI/CD**: Complete pipeline for automated SBOM generation and security analysis
- **Graceful Degradation**: Falls back to built-in parsers when external tools are unavailable

## Project Structure

```
.
├── src/
│   ├── sbom_generator/       # Main orchestration tool
│   └── example_app/           # Example C/C++ application
├── config/                    # Configuration files and metadata schemas
├── tools/                     # External tool installation scripts
├── scripts/                   # Helper scripts
├── keys/                      # PKI key storage (gitignored)
├── sboms/                     # Generated SBOMs
├── reports/                   # Vulnerability reports
└── .gitlab-ci.yml            # CI/CD pipeline configuration

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Check which SBOM tools are available
python -m src.sbom_generator.main tools-status

# Generate PKI keys for signing
bash scripts/generate_keys.sh keys RSA-3072

# Build example application and generate SBOM
python -m src.sbom_generator.main generate --project src/example_app --output sboms/example.json

# Validate SBOM against NTIA minimum elements
python -m src.sbom_generator.main validate sboms/example.json --ntia

# Sign the SBOM
python -m src.sbom_generator.main sign sboms/example.json --key keys/private.pem

# Validate signatures (note: SBOM must be signed first)
python -m src.sbom_generator.main validate sboms/example.json --signatures

# Scan for vulnerabilities
python -m src.sbom_generator.main scan sboms/example.json --output reports/vulnerabilities.json

# Or run the complete pipeline at once
python -m src.sbom_generator.main pipeline --project src/example_app --output-dir artifacts
```

## Custom Component Metadata

The tool supports multiple formats for tracking custom application components:

- **CSV**: Simple comma-separated format
- **JSON**: Structured dependency data
- **XML**: CycloneDX-compatible XML format

Place metadata files in your project directory with naming conventions:
- `components.csv`
- `components.json`
- `components.xml`

## Signing SBOMs

The tool uses OpenSSL for SBOM signing with CNSA 1.0 compliant algorithms:
- RSA-3072 or RSA-4096
- ECDSA P-384

```bash
# Generate key pair (if not already done)
bash scripts/generate_keys.sh keys RSA-3072

# Sign an SBOM
python -m src.sbom_generator.main sign sboms/example.json --key keys/private.pem --algorithm RSA-3072

# Validate SBOM including NTIA compliance and signatures
python -m src.sbom_generator.main validate sboms/example.json --ntia --signatures
```

## GitLab CI/CD

The `.gitlab-ci.yml` pipeline includes:
1. **Build**: Compile C/C++ application
2. **Generate SBOM**: Create comprehensive SBOM
3. **Sign**: Cryptographically sign the SBOM
4. **Validate**: Check NTIA compliance
5. **Scan**: Vulnerability analysis
6. **Report**: Generate artifacts

## Architecture

The tool uses a modular architecture:
- Metadata parsers for custom components
- Tool adapters for COTS integration
- SBOM merger for combining outputs
- Signing infrastructure with key management
- Validation engine for compliance checking
- Scanner integration for security analysis

## Security Notes

- **Never commit private keys** to version control
- Use environment variables for sensitive data in CI/CD
- Rotate signing keys regularly
- Store keys securely in production (e.g., HashiCorp Vault)

## License

This toolchain is provided as an example implementation for SBOM generation and security workflows.
