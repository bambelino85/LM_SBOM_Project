"""
Integration with COTS SBOM tools (Syft, Trivy, CycloneDX-CLI)
"""

import json
import subprocess
import os
from pathlib import Path
from typing import Dict, Optional


class ToolIntegration:
    """Wrapper for external SBOM generation tools"""
    
    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
    
    def run_tool(self, tool_name: str) -> Optional[Dict]:
        """Run specified SBOM tool and return results"""
        
        if tool_name == 'syft':
            return self._run_syft()
        elif tool_name == 'trivy':
            return self._run_trivy()
        elif tool_name == 'cyclonedx':
            return self._run_cyclonedx()
        elif tool_name == 'distro2sbom':
            return self._run_distro2sbom()
        elif tool_name == 'hoppr':
            return self._run_hoppr()
        else:
            raise ValueError(f"Unknown tool: {tool_name}")
    
    def _run_syft(self) -> Optional[Dict]:
        """Run Syft SBOM scanner"""
        try:
            # Check if syft is installed
            result = subprocess.run(
                ['syft', '--version'],
                capture_output=True,
                timeout=10
            )
            
            if result.returncode != 0:
                print("Syft not installed, skipping...")
                return None
            
            # Run syft
            output_file = Path('/tmp/syft-output.json')
            result = subprocess.run(
                ['syft', str(self.project_path), '-o', 'cyclonedx-json', '--file', str(output_file)],
                capture_output=True,
                timeout=60,
                text=True
            )
            
            if result.returncode == 0 and output_file.exists():
                with open(output_file, 'r') as f:
                    return json.load(f)
            
            return None
            
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            print(f"Syft execution failed: {e}")
            return None
    
    def _run_trivy(self) -> Optional[Dict]:
        """Run Trivy SBOM scanner"""
        try:
            # Check if trivy is installed
            result = subprocess.run(
                ['trivy', '--version'],
                capture_output=True,
                timeout=10
            )
            
            if result.returncode != 0:
                print("Trivy not installed, skipping...")
                return None
            
            # Run trivy
            output_file = Path('/tmp/trivy-output.json')
            result = subprocess.run(
                ['trivy', 'fs', '--format', 'cyclonedx', '--output', str(output_file), str(self.project_path)],
                capture_output=True,
                timeout=60,
                text=True
            )
            
            if result.returncode == 0 and output_file.exists():
                with open(output_file, 'r') as f:
                    return json.load(f)
            
            return None
            
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            print(f"Trivy execution failed: {e}")
            return None
    
    def _run_cyclonedx(self) -> Optional[Dict]:
        """Run CycloneDX CLI"""
        try:
            # Check if cyclonedx is installed
            result = subprocess.run(
                ['cyclonedx-cli', '--version'],
                capture_output=True,
                timeout=10
            )
            
            if result.returncode != 0:
                print("CycloneDX CLI not installed, skipping...")
                return None
            
            # For now, return None as CycloneDX-CLI is more for manipulation
            # than generation. It will be used in the merger.
            return None
            
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            print(f"CycloneDX CLI check failed: {e}")
            return None
    
    def _run_distro2sbom(self) -> Optional[Dict]:
        """Run Distro2SBOM for OS package scanning"""
        try:
            # Check if distro2sbom is installed
            result = subprocess.run(
                ['distro2sbom', '--version'],
                capture_output=True,
                timeout=10
            )
            
            if result.returncode != 0:
                print("Distro2SBOM not installed, skipping...")
                return None
            
            # Run distro2sbom
            output_file = Path('/tmp/distro2sbom-output.json')
            result = subprocess.run(
                ['distro2sbom', '--format', 'cyclonedx', '--output-file', str(output_file)],
                capture_output=True,
                timeout=60,
                text=True
            )
            
            if result.returncode == 0 and output_file.exists():
                with open(output_file, 'r') as f:
                    return json.load(f)
            
            return None
            
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            print(f"Distro2SBOM execution failed: {e}")
            return None
    
    def _run_hoppr(self) -> Optional[Dict]:
        """Run Hoppr for SBOM validation (returns None as it's a validator, not generator)"""
        try:
            # Check if hoppr is installed
            result = subprocess.run(
                ['hoppr', '--version'],
                capture_output=True,
                timeout=10
            )
            
            if result.returncode != 0:
                print("Hoppr not installed, skipping...")
                return None
            
            # Hoppr is a validator/enhancer, not a generator
            # It will be used in the validator module
            return None
            
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            print(f"Hoppr check failed: {e}")
            return None
    
    def check_tool_availability(self) -> Dict[str, bool]:
        """Check which SBOM tools are available"""
        tools = {
            'syft': False,
            'trivy': False,
            'cyclonedx-cli': False,
            'grype': False,
            'hoppr': False,
            'distro2sbom': False
        }
        
        for tool in tools.keys():
            try:
                cmd = tool if tool != 'cyclonedx-cli' else 'cyclonedx-cli'
                result = subprocess.run(
                    [cmd, '--version'],
                    capture_output=True,
                    timeout=5
                )
                tools[tool] = (result.returncode == 0)
            except (subprocess.TimeoutExpired, FileNotFoundError):
                tools[tool] = False
        
        return tools
