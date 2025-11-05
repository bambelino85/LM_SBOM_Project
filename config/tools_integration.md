# SBOM Tool Integration Guide

## Overview

The SBOM Generator integrates with multiple Commercial Off-The-Shelf (COTS) tools to provide comprehensive SBOM generation, validation, and vulnerability scanning capabilities.

## Integrated Tools

### SBOM Generation Tools

#### 1. Syft (Anchore)
- **Purpose**: Package and file system dependency scanning
- **Output**: CycloneDX JSON format
- **Usage**: Automatically scans project directory for dependencies
- **Fallback**: Custom metadata parser if unavailable

#### 2. Trivy (Aqua Security)
- **Purpose**: Comprehensive vulnerability and SBOM generation
- **Output**: CycloneDX JSON format
- **Usage**: Scans file systems and containers
- **Fallback**: Custom metadata parser if unavailable

#### 3. Distro2SBOM
- **Purpose**: OS distribution package scanning
- **Output**: CycloneDX format
- **Usage**: Scans system packages (apt, yum, etc.)
- **Fallback**: Skipped if unavailable

#### 4. CycloneDX-CLI
- **Purpose**: SBOM manipulation and format conversion
- **Output**: Various CycloneDX formats
- **Usage**: Used for SBOM merging and transformation
- **Fallback**: Built-in Python merger if unavailable

### Validation Tools

#### 5. Hoppr
- **Purpose**: NTIA minimum elements validation
- **Output**: Validation report
- **Usage**: Primary validator for NTIA compliance
- **Fallback**: Built-in NTIA validator
- **Command**: `hoppr validate --ntia <sbom-file>`

### Vulnerability Scanning Tools

#### 6. Grype (Anchore)
- **Purpose**: CVE vulnerability scanning
- **Output**: JSON/SARIF reports
- **Usage**: Scans SBOM components against vulnerability databases
- **Fallback**: Simulated scanner for demonstration
- **Command**: `grype sbom:<sbom-file> -o json`

## Tool Installation

### Linux (Debian/Ubuntu)

```bash
# Syft
curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh | sh -s -- -b /usr/local/bin

# Grype
curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b /usr/local/bin

# Trivy
sudo apt-get install wget apt-transport-https gnupg lsb-release
wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | sudo apt-key add -
echo "deb https://aquasecurity.github.io/trivy-repo/deb $(lsb_release -sc) main" | sudo tee -a /etc/apt/sources.list.d/trivy.list
sudo apt-get update
sudo apt-get install trivy
```

### Using Homebrew (macOS/Linux)

```bash
brew install syft grype
```

### Container-Based (Recommended for CI/CD)

```yaml
# GitLab CI/CD example
generate_sbom:
  image: anchore/syft:latest
  script:
    - syft dir:. -o cyclonedx-json
```

## Graceful Degradation

The SBOM Generator is designed to work with or without external tools:

| Tool | When Available | When Unavailable |
|------|---------------|------------------|
| Syft | Scans dependencies | Uses custom metadata |
| Trivy | Generates SBOM | Uses custom metadata |
| Distro2SBOM | Scans OS packages | Skipped |
| Hoppr | Validates NTIA | Built-in validator |
| Grype | CVE scanning | Simulated results |
| CycloneDX-CLI | SBOM manipulation | Built-in Python merger |

## Checking Tool Availability

Use the built-in status command:

```bash
python -m src.sbom_generator.main tools-status
```

This will show which tools are installed and available.

## CI/CD Integration

### GitLab CI/CD

The provided `.gitlab-ci.yml` uses container images for all tools:

```yaml
stages:
  - build
  - sbom
  - validate
  - scan

generate_sbom:
  image: anchore/syft:latest
  # ... configuration

validate:
  image: <hoppr-image>
  # ... configuration

scan:
  image: anchore/grype:latest
  # ... configuration
```

### GitHub Actions

```yaml
- name: Generate SBOM
  uses: anchore/sbom-action@v0
  with:
    path: ./src
    format: cyclonedx-json
```

## Tool-Specific Configuration

### Syft Options
```bash
syft dir:. \
  -o cyclonedx-json \
  --file sbom.json \
  --scope all-layers
```

### Hoppr Validation
```bash
hoppr validate \
  --ntia \
  --file sbom.json \
  --output validation-report.json
```

### Grype Scanning
```bash
grype sbom:sbom.json \
  -o json \
  --file vulnerability-report.json \
  --severity medium
```

## Best Practices

1. **Use containers in CI/CD**: Ensures consistent tool versions
2. **Pin tool versions**: Avoid unexpected behavior from updates
3. **Cache tool binaries**: Speed up pipeline execution
4. **Set timeout values**: Prevent hanging scans
5. **Enable parallel execution**: Run independent tools concurrently

## Troubleshooting

### Tool Not Found

```
Error: Syft execution failed: [Errno 2] No such file or directory: 'syft'
```

**Solution**: Install the tool or rely on built-in fallback

### Permission Denied

```
Error: Permission denied when accessing /var/lib/dpkg
```

**Solution**: Run with appropriate permissions or use container-based approach

### Timeout Errors

```
Error: TimeoutExpired after 60 seconds
```

**Solution**: Increase timeout values for large codebases

## References

- [Syft Documentation](https://github.com/anchore/syft)
- [Trivy Documentation](https://github.com/aquasecurity/trivy)
- [Grype Documentation](https://github.com/anchore/grype)
- [CycloneDX Specification](https://cyclonedx.org/)
- [NTIA Minimum Elements](https://www.ntia.gov/report/2021/minimum-elements-software-bill-materials-sbom)
