"""
Vulnerability scanning using Grype and other tools
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class VulnerabilityScanner:
    """Scan SBOMs for known vulnerabilities"""
    
    SEVERITY_LEVELS = ['low', 'medium', 'high', 'critical']
    
    def __init__(self, sbom_file: str):
        self.sbom_file = Path(sbom_file)
    
    def scan(self, min_severity: str = 'medium') -> Dict:
        """Scan SBOM for vulnerabilities"""
        
        if min_severity not in self.SEVERITY_LEVELS:
            raise ValueError(f"Invalid severity: {min_severity}")
        
        # Try to use Grype if available
        grype_results = self._run_grype()
        
        if grype_results:
            return self._process_grype_results(grype_results, min_severity)
        else:
            # Fall back to simulated scan
            return self._simulated_scan(min_severity)
    
    def _run_grype(self) -> Optional[Dict]:
        """Run Grype vulnerability scanner"""
        try:
            # Check if grype is installed
            result = subprocess.run(
                ['grype', '--version'],
                capture_output=True,
                timeout=10
            )
            
            if result.returncode != 0:
                print("Grype not installed, using simulated scan...")
                return None
            
            # Run grype on SBOM
            result = subprocess.run(
                ['grype', f'sbom:{self.sbom_file}', '-o', 'json'],
                capture_output=True,
                timeout=120,
                text=True
            )
            
            if result.returncode == 0:
                return json.loads(result.stdout)
            
            return None
            
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            print(f"Grype execution failed: {e}")
            return None
    
    def _process_grype_results(self, results: Dict, min_severity: str) -> Dict:
        """Process Grype scan results"""
        
        vulnerabilities = []
        severity_filter = self.SEVERITY_LEVELS.index(min_severity)
        
        for match in results.get('matches', []):
            vuln = match.get('vulnerability', {})
            severity = vuln.get('severity', 'unknown').lower()
            
            if severity in self.SEVERITY_LEVELS:
                severity_level = self.SEVERITY_LEVELS.index(severity)
                if severity_level >= severity_filter:
                    vulnerabilities.append({
                        'id': vuln.get('id', 'UNKNOWN'),
                        'severity': severity,
                        'package': match.get('artifact', {}).get('name', 'unknown'),
                        'version': match.get('artifact', {}).get('version', 'unknown'),
                        'description': vuln.get('description', ''),
                        'fix_versions': vuln.get('fix', {}).get('versions', []),
                        'urls': vuln.get('urls', [])
                    })
        
        return {
            'scan_timestamp': datetime.utcnow().isoformat() + 'Z',
            'sbom_file': str(self.sbom_file),
            'scanner': 'Grype',
            'vulnerabilities': vulnerabilities,
            'summary': {
                'total': len(vulnerabilities),
                'by_severity': self._count_by_severity(vulnerabilities)
            }
        }
    
    def _simulated_scan(self, min_severity: str) -> Dict:
        """Simulated vulnerability scan for demonstration"""
        
        # Load SBOM to get components
        with open(self.sbom_file, 'r') as f:
            sbom_data = json.load(f)
        
        components = sbom_data.get('components', [])
        
        # Simulate finding some vulnerabilities in common libraries
        vulnerabilities = []
        
        # Example: Flag any component with "old" patterns as potentially vulnerable
        for component in components:
            name = component.get('name', '').lower()
            version = component.get('version', '0.0.0')
            
            # Simulate: components without proper version might have issues
            if version in ['0.0.0', '1.0.0', 'unknown']:
                vulnerabilities.append({
                    'id': f'DEMO-{hash(name) % 10000}',
                    'severity': 'low',
                    'package': component.get('name', 'unknown'),
                    'version': version,
                    'description': f'Component {component.get("name")} has generic version number - may need review',
                    'fix_versions': [],
                    'urls': []
                })
        
        # Filter by minimum severity
        severity_filter = self.SEVERITY_LEVELS.index(min_severity)
        filtered_vulns = [
            v for v in vulnerabilities
            if self.SEVERITY_LEVELS.index(v['severity']) >= severity_filter
        ]
        
        return {
            'scan_timestamp': datetime.utcnow().isoformat() + 'Z',
            'sbom_file': str(self.sbom_file),
            'scanner': 'Simulated Scanner (Grype not available)',
            'vulnerabilities': filtered_vulns,
            'summary': {
                'total': len(filtered_vulns),
                'by_severity': self._count_by_severity(filtered_vulns)
            },
            'note': 'This is a simulated scan. Install Grype for real vulnerability detection.'
        }
    
    def _count_by_severity(self, vulnerabilities: List[Dict]) -> Dict[str, int]:
        """Count vulnerabilities by severity"""
        counts = {sev: 0 for sev in self.SEVERITY_LEVELS}
        
        for vuln in vulnerabilities:
            severity = vuln.get('severity', 'unknown')
            if severity in counts:
                counts[severity] += 1
        
        return counts
