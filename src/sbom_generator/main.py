#!/usr/bin/env python3
"""
Main orchestration script for SBOM generation
"""

import click
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

from .metadata_parser import MetadataParser
from .sbom_merger import SBOMMerger
from .tool_integration import ToolIntegration
from .signer import SBOMSigner
from .validator import SBOMValidator
from .scanner import VulnerabilityScanner


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """SBOM Generator for C/C++ Applications
    
    A comprehensive toolchain for generating, signing, and validating
    Software Bills of Materials (SBOMs) with vulnerability scanning.
    """
    pass


@cli.command()
@click.option('--project', required=True, help='Path to project directory')
@click.option('--output', required=True, help='Output SBOM file path')
@click.option('--format', default='json', type=click.Choice(['json', 'xml']), help='SBOM output format')
@click.option('--metadata', help='Custom metadata file (CSV/JSON/XML)')
@click.option('--include-tools', multiple=True, help='SBOM tools to use (syft, trivy, cyclonedx)')
def generate(project, output, format, metadata, include_tools):
    """Generate SBOM for a C/C++ project"""
    click.echo(f"🔍 Generating SBOM for project: {project}")
    
    try:
        # Parse custom component metadata
        parser = MetadataParser(project, metadata)
        custom_components = parser.parse()
        click.echo(f"✓ Found {len(custom_components)} custom components")
        
        # Run SBOM tools
        tools = include_tools if include_tools else ['syft', 'trivy', 'distro2sbom', 'cyclonedx']
        integration = ToolIntegration(project)
        sbom_outputs = []
        
        for tool in tools:
            click.echo(f"  Running {tool}...")
            try:
                tool_output = integration.run_tool(tool)
                if tool_output:
                    sbom_outputs.append(tool_output)
                    click.echo(f"  ✓ {tool} completed")
            except Exception as e:
                click.echo(f"  ⚠ {tool} failed: {str(e)}", err=True)
        
        # Merge SBOMs
        merger = SBOMMerger()
        merged_sbom = merger.merge(sbom_outputs, custom_components, format)
        click.echo("✓ Merged SBOM data")
        
        # Write output
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output, 'w') as f:
            if format == 'json':
                json.dump(merged_sbom, f, indent=2)
            else:
                f.write(merged_sbom)
        
        click.echo(f"✓ SBOM written to: {output}")
        click.echo(f"\n🎉 SBOM generation complete!")
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('sbom_file')
@click.option('--key', required=True, help='Private key file for signing')
@click.option('--algorithm', default='RSA-3072', help='Signing algorithm (RSA-3072, RSA-4096, ECDSA-P384)')
def sign(sbom_file, key, algorithm):
    """Sign an SBOM with PKI"""
    click.echo(f"🔐 Signing SBOM: {sbom_file}")
    
    try:
        signer = SBOMSigner(key, algorithm)
        signed_sbom = signer.sign(sbom_file)
        
        # Write signed SBOM back
        with open(sbom_file, 'w') as f:
            json.dump(signed_sbom, f, indent=2)
        
        click.echo(f"✓ SBOM signed successfully")
        click.echo(f"  Algorithm: {algorithm}")
        click.echo(f"  Key: {key}")
        
    except Exception as e:
        click.echo(f"❌ Signing failed: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('sbom_file')
@click.option('--ntia', is_flag=True, help='Validate against NTIA minimum elements')
@click.option('--schema', is_flag=True, help='Validate against CycloneDX schema')
@click.option('--signatures', is_flag=True, help='Validate embedded signatures')
def validate(sbom_file, ntia, schema, signatures):
    """Validate SBOM compliance"""
    click.echo(f"✅ Validating SBOM: {sbom_file}")
    
    try:
        validator = SBOMValidator(sbom_file)
        
        results = {
            'file': sbom_file,
            'valid': True,
            'checks': []
        }
        
        # If no specific validation requested, do NTIA by default
        if not ntia and not schema and not signatures:
            ntia = True
        
        if ntia:
            click.echo("  Checking NTIA minimum elements...")
            ntia_result = validator.validate_ntia()
            results['checks'].append(ntia_result)
            if not ntia_result['passed']:
                results['valid'] = False
                click.echo(f"  ❌ NTIA validation failed")
                for issue in ntia_result.get('issues', []):
                    click.echo(f"    - {issue}")
            else:
                click.echo(f"  ✓ NTIA validation passed")
        
        if schema:
            click.echo("  Checking CycloneDX schema...")
            schema_result = validator.validate_schema()
            results['checks'].append(schema_result)
            if not schema_result['passed']:
                results['valid'] = False
                click.echo(f"  ❌ Schema validation failed")
            else:
                click.echo(f"  ✓ Schema validation passed")
        
        if signatures:
            click.echo("  Checking signatures...")
            sig_result = validator.validate_signatures()
            results['checks'].append(sig_result)
            if not sig_result['passed']:
                results['valid'] = False
                click.echo(f"  ❌ Signature validation failed")
                for issue in sig_result.get('issues', []):
                    click.echo(f"    - {issue}")
            else:
                sig_count = sig_result.get('signature_count', 0)
                click.echo(f"  ✓ Signature validation passed ({sig_count} signature(s))")
        
        if results['valid']:
            click.echo(f"\n🎉 SBOM is valid!")
        else:
            click.echo(f"\n❌ SBOM validation failed")
            sys.exit(1)
            
    except Exception as e:
        click.echo(f"❌ Validation error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('sbom_file')
@click.option('--output', help='Output report file')
@click.option('--format', default='json', type=click.Choice(['json', 'table', 'sarif']), help='Report format')
@click.option('--severity', default='medium', type=click.Choice(['low', 'medium', 'high', 'critical']), help='Minimum severity')
def scan(sbom_file, output, format, severity):
    """Scan SBOM for vulnerabilities"""
    click.echo(f"🔎 Scanning for vulnerabilities: {sbom_file}")
    
    try:
        scanner = VulnerabilityScanner(sbom_file)
        results = scanner.scan(min_severity=severity)
        
        # Display summary
        total_vulns = len(results.get('vulnerabilities', []))
        click.echo(f"\n📊 Scan Results:")
        click.echo(f"  Total vulnerabilities: {total_vulns}")
        
        severity_counts = {}
        for vuln in results.get('vulnerabilities', []):
            sev = vuln.get('severity', 'unknown')
            severity_counts[sev] = severity_counts.get(sev, 0) + 1
        
        for sev, count in sorted(severity_counts.items()):
            click.echo(f"  {sev.upper()}: {count}")
        
        # Write report
        if output:
            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output, 'w') as f:
                json.dump(results, f, indent=2)
            click.echo(f"\n✓ Report written to: {output}")
        
        if total_vulns > 0:
            click.echo(f"\n⚠ Vulnerabilities detected!")
            sys.exit(1)
        else:
            click.echo(f"\n🎉 No vulnerabilities found!")
        
    except Exception as e:
        click.echo(f"❌ Scan error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def tools_status():
    """Check availability of external SBOM tools"""
    click.echo("🔧 Checking SBOM Tool Availability")
    click.echo("=" * 50)
    click.echo("")
    
    from .tool_integration import ToolIntegration
    
    # Create a dummy instance just to check tools
    integration = ToolIntegration(".")
    tools = integration.check_tool_availability()
    
    for tool, available in tools.items():
        status = "✓ Installed" if available else "✗ Not installed"
        color = 'green' if available else 'yellow'
        click.echo(f"  {click.style(tool, fg=color)}: {status}")
    
    click.echo("")
    installed_count = sum(1 for v in tools.values() if v)
    click.echo(f"Installed: {installed_count}/{len(tools)} tools")
    
    if installed_count == 0:
        click.echo("\n⚠  No external tools found. Using built-in fallbacks.")
        click.echo("   See config/tools_integration.md for installation instructions.")
    elif installed_count < len(tools):
        click.echo("\n💡 Some tools are missing. The system will use fallbacks where needed.")
        click.echo("   For full functionality, install missing tools.")


@cli.command()
@click.option('--project', required=True, help='Path to project directory')
@click.option('--output-dir', default='artifacts', help='Output directory for all artifacts')
def pipeline(project, output_dir):
    """Run complete SBOM pipeline (generate, sign, validate, scan)"""
    click.echo("🚀 Running complete SBOM pipeline\n")
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    sbom_file = output_dir / "sbom.json"
    report_file = output_dir / "vulnerability-report.json"
    
    # Step 1: Generate
    click.echo("Step 1: Generate SBOM")
    ctx = click.get_current_context()
    ctx.invoke(generate, project=project, output=str(sbom_file), format='json', metadata=None, include_tools=[])
    
    # Step 2: Validate
    click.echo("\nStep 2: Validate SBOM")
    ctx.invoke(validate, sbom_file=str(sbom_file), ntia=True, schema=False)
    
    # Step 3: Scan
    click.echo("\nStep 3: Scan for vulnerabilities")
    try:
        ctx.invoke(scan, sbom_file=str(sbom_file), output=str(report_file), format='json', severity='medium')
    except SystemExit:
        pass  # Continue even if vulnerabilities found
    
    click.echo(f"\n✅ Pipeline complete! Artifacts in: {output_dir}")


if __name__ == '__main__':
    cli()
