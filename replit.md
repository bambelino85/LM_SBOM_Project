# SBOM Generator Project

## Overview
Comprehensive Software Bill of Materials (SBOM) generation, signing, and validation toolchain for C/C++ applications. The tool integrates multiple COTS SBOM tools and provides custom component tracking, PKI-based signing, NTIA compliance validation, and vulnerability scanning.

## Recent Changes
- **2025-11-05**: Initial project creation
  - Implemented Python orchestration framework with CLI interface
  - Created metadata parsers for CSV, JSON, and XML formats
  - Built SBOM merger combining COTS tools with custom components
  - Implemented PKI-based signing with CNSA 1.0 compliant algorithms (RSA-3072, RSA-4096, ECDSA-P384)
  - Added NTIA minimum elements validation
  - Integrated vulnerability scanning (Grype when available, simulated fallback)
  - Created example C/C++ application with 3 components and 2-level dependencies
  - Configured GitLab CI/CD pipeline with complete SBOM workflow

## Project Architecture

### Core Components
1. **Metadata Parser** (`src/sbom_generator/metadata_parser.py`)
   - Supports CSV, JSON, and XML custom component metadata
   - Auto-discovery of metadata files
   - Project scanning fallback for undocumented components

2. **Tool Integration** (`src/sbom_generator/tool_integration.py`)
   - Wrappers for Syft, Trivy, CycloneDX-CLI
   - Graceful degradation when tools unavailable
   - CycloneDX JSON output format

3. **SBOM Merger** (`src/sbom_generator/sbom_merger.py`)
   - Combines outputs from multiple SBOM tools
   - Merges custom component data
   - Produces unified CycloneDX 1.4 format

4. **PKI Signer** (`src/sbom_generator/signer.py`)
   - OpenSSL-based cryptographic signing
   - CNSA 1.0 compliant algorithms
   - Embedded signatures maintaining SBOM validity

5. **Validator** (`src/sbom_generator/validator.py`)
   - NTIA minimum elements validation
   - CycloneDX schema validation
   - Signature verification

6. **Vulnerability Scanner** (`src/sbom_generator/scanner.py`)
   - Grype integration for security scanning
   - Severity-based filtering
   - JSON/SARIF report generation

### Example Application
**Location**: `src/example_app/`

Multi-level C dependency structure:
- **lib1 (math-utils)**: Base mathematical operations
- **lib2 (string-utils)**: String utilities (depends on lib1)
- **main (example-app)**: Application entry point (depends on lib1 and lib2)

Metadata formats:
- `components.json`: Structured component definitions
- `components.csv`: Simple tabular format

### CI/CD Pipeline
**File**: `.gitlab-ci.yml`

Stages:
1. **Build**: Compile C/C++ application
2. **SBOM**: Generate comprehensive SBOM
3. **Sign**: Cryptographically sign SBOM
4. **Validate**: Check NTIA compliance
5. **Scan**: Vulnerability analysis
6. **Report**: Collect all artifacts

## Key Features

### Supported SBOM Tools
- **CycloneDX-CLI**: SBOM manipulation
- **Syft**: Dependency scanning
- **Trivy**: Vulnerability and SBOM generation
- **Hoppr**: SBOM validation
- **Grype**: Vulnerability scanning

### Metadata Formats
- CSV: Simple comma-separated values
- JSON: Structured component definitions
- XML: CycloneDX-compatible format

### Cryptographic Algorithms
- RSA-3072 (CNSA 1.0 compliant)
- RSA-4096 (Enhanced security)
- ECDSA P-384 (CNSA 1.0 compliant)

### Output Formats
- CycloneDX JSON 1.4
- CycloneDX XML 1.4 (planned)
- SARIF for vulnerability reports (planned)

## Usage

### Command-Line Interface

```bash
# Generate SBOM
python -m src.sbom_generator.main generate --project <path> --output <file>

# Sign SBOM
python -m src.sbom_generator.main sign <sbom-file> --key keys/private.pem

# Validate SBOM
python -m src.sbom_generator.main validate <sbom-file> --ntia

# Scan vulnerabilities
python -m src.sbom_generator.main scan <sbom-file> --output report.json

# Run complete pipeline
python -m src.sbom_generator.main pipeline --project <path> --output-dir artifacts
```

### Quick Demo

```bash
# Run the demonstration script
bash demo.sh
```

## File Structure

```
├── src/
│   ├── sbom_generator/       # Main Python package
│   │   ├── main.py          # CLI entry point
│   │   ├── metadata_parser.py
│   │   ├── tool_integration.py
│   │   ├── sbom_merger.py
│   │   ├── signer.py
│   │   ├── validator.py
│   │   └── scanner.py
│   └── example_app/          # Example C/C++ project
│       ├── lib1/            # Math utilities
│       ├── lib2/            # String utilities (depends on lib1)
│       ├── main/            # Application entry point
│       ├── components.json  # Metadata
│       └── Makefile
├── config/                   # Configuration files
├── scripts/                  # Helper scripts
│   ├── generate_keys.sh     # PKI key generation
│   └── install_tools.sh     # Tool installation guide
├── keys/                     # PKI keys (gitignored)
├── sboms/                    # Generated SBOMs
├── artifacts/                # Build and pipeline outputs
├── .gitlab-ci.yml           # CI/CD pipeline
├── requirements.txt         # Python dependencies
└── demo.sh                  # Quick demonstration
```

## Dependencies

### Python Libraries
- click: CLI framework
- lxml: XML parsing
- PyYAML: YAML configuration
- cryptography: OpenSSL bindings
- requests: HTTP client
- jsonschema: JSON validation

### External Tools (Optional)
- Syft: Enhanced SBOM generation
- Trivy: Container and FS scanning
- Grype: Vulnerability detection
- Hoppr: SBOM validation
- CycloneDX-CLI: SBOM manipulation

### Build Tools
- GCC/Clang: C/C++ compilation
- Make: Build automation
- OpenSSL: Key generation

## Security Considerations

1. **Key Management**
   - Private keys are gitignored
   - Use environment variables in CI/CD
   - Implement key rotation policies
   - Consider hardware security modules (HSM) for production

2. **CNSA Compliance**
   - Currently supports CNSA 1.0 algorithms
   - Architecture ready for CNSA 2.0 post-quantum algorithms
   - Future: ML-KEM, ML-DSA support

3. **Vulnerability Scanning**
   - Regular SBOM updates
   - Automated pipeline execution
   - Severity-based alerting

## Next Steps

### Planned Enhancements
1. **Post-Quantum Cryptography**
   - ML-KEM (Module-Lattice-Based Key Encapsulation)
   - ML-DSA (Module-Lattice-Based Digital Signature)
   - CNSA 2.0 compliance

2. **Container Support**
   - Docker/Podman image scanning
   - Multi-stage build SBOMs
   - Layer-by-layer analysis

3. **Enhanced Tooling**
   - Web of Trust (GPG) alternative
   - SBOM diff and version comparison
   - Web dashboard for visualization

4. **Integration**
   - GitHub Actions workflow
   - Jenkins pipeline support
   - Cloud-native deployment (K8s)

## User Preferences
- None specified yet

## Notes
- Replit environment doesn't support Docker/Podman
- External SBOM tools optional (graceful degradation)
- CI/CD pipeline designed for GitLab runners with full tooling
