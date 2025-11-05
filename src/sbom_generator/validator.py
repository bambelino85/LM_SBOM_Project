"""
SBOM validation against NTIA minimum elements and CycloneDX schema
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, List


class SBOMValidator:
    """Validate SBOM compliance with standards"""
    
    # NTIA Minimum Elements for an SBOM
    NTIA_REQUIRED_FIELDS = {
        'supplier': ['author', 'supplier', 'manufacturer'],
        'component_name': ['name'],
        'version': ['version'],
        'dependencies': ['dependencies', 'pedigree'],
        'author': ['author', 'authors'],
        'timestamp': ['timestamp']
    }
    
    def __init__(self, sbom_file: str):
        self.sbom_file = Path(sbom_file)
        self.sbom_data = self._load_sbom()
    
    def _load_sbom(self) -> Dict:
        """Load SBOM from file"""
        with open(self.sbom_file, 'r') as f:
            return json.load(f)
    
    def validate_ntia(self) -> Dict:
        """Validate SBOM against NTIA minimum elements using Hoppr if available"""
        # Try to use Hoppr for validation first
        hoppr_result = self._validate_with_hoppr()
        if hoppr_result is not None:
            return hoppr_result
        
        # Fall back to built-in validation
        return self._validate_ntia_builtin()
    
    def _validate_with_hoppr(self) -> Dict:
        """Use Hoppr for NTIA validation if available"""
        try:
            # Check if hoppr is installed
            result = subprocess.run(
                ['hoppr', '--version'],
                capture_output=True,
                timeout=10
            )
            
            if result.returncode != 0:
                return None
            
            # Run hoppr validation
            result = subprocess.run(
                ['hoppr', 'validate', '--ntia', str(self.sbom_file)],
                capture_output=True,
                timeout=30,
                text=True
            )
            
            # Parse hoppr output
            if result.returncode == 0:
                return {
                    'validator': 'Hoppr NTIA Validator',
                    'passed': True,
                    'issues': [],
                    'output': result.stdout
                }
            else:
                # Parse errors from hoppr output
                issues = result.stderr.split('\n') if result.stderr else []
                return {
                    'validator': 'Hoppr NTIA Validator',
                    'passed': False,
                    'issues': [i for i in issues if i.strip()],
                    'output': result.stdout
                }
            
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
            # Hoppr not available, return None to fall back
            return None
    
    def _validate_ntia_builtin(self) -> Dict:
        """Built-in NTIA validation (fallback when Hoppr unavailable)"""
        issues = []
        passed = True
        
        # Check SBOM metadata
        if 'metadata' not in self.sbom_data:
            issues.append("Missing 'metadata' section")
            passed = False
        else:
            metadata = self.sbom_data['metadata']
            
            # Check timestamp
            if 'timestamp' not in metadata:
                issues.append("Missing timestamp in metadata")
                passed = False
            
            # Check for component information
            if 'component' not in metadata:
                issues.append("Missing main component in metadata")
                passed = False
        
        # Check components
        if 'components' not in self.sbom_data:
            issues.append("Missing 'components' section")
            passed = False
        else:
            components = self.sbom_data['components']
            
            if len(components) == 0:
                issues.append("No components found in SBOM")
                passed = False
            
            # Validate each component
            for idx, component in enumerate(components):
                comp_issues = self._validate_component_ntia(component, idx)
                issues.extend(comp_issues)
                if comp_issues:
                    passed = False
        
        return {
            'validator': 'NTIA Minimum Elements (Built-in)',
            'passed': passed,
            'issues': issues,
            'components_checked': len(self.sbom_data.get('components', []))
        }
    
    def _validate_component_ntia(self, component: Dict, index: int) -> List[str]:
        """Validate individual component against NTIA requirements"""
        issues = []
        
        # Check component name
        if 'name' not in component or not component['name']:
            issues.append(f"Component {index}: Missing or empty 'name'")
        
        # Check version
        if 'version' not in component or not component['version']:
            issues.append(f"Component {index}: Missing or empty 'version'")
        
        # Check supplier/author (at least one should be present)
        has_supplier_info = any(
            field in component and component[field]
            for field in ['author', 'supplier', 'manufacturer', 'publisher']
        )
        if not has_supplier_info:
            issues.append(f"Component {index} ({component.get('name', 'unknown')}): Missing supplier/author information")
        
        # Check for unique identifier (bom-ref, purl, cpe)
        has_identifier = any(
            field in component and component[field]
            for field in ['bom-ref', 'purl', 'cpe']
        )
        if not has_identifier:
            issues.append(f"Component {index} ({component.get('name', 'unknown')}): Missing unique identifier (bom-ref, purl, or cpe)")
        
        return issues
    
    def validate_schema(self) -> Dict:
        """Validate SBOM against CycloneDX schema"""
        issues = []
        passed = True
        
        # Basic schema validation
        required_fields = ['bomFormat', 'specVersion', 'version']
        
        for field in required_fields:
            if field not in self.sbom_data:
                issues.append(f"Missing required field: {field}")
                passed = False
        
        # Check bomFormat
        if self.sbom_data.get('bomFormat') != 'CycloneDX':
            issues.append(f"Invalid bomFormat: expected 'CycloneDX', got '{self.sbom_data.get('bomFormat')}'")
            passed = False
        
        # Check specVersion format
        spec_version = self.sbom_data.get('specVersion', '')
        if not spec_version or not isinstance(spec_version, str):
            issues.append("Invalid or missing specVersion")
            passed = False
        
        # Validate component structure
        if 'components' in self.sbom_data:
            for idx, component in enumerate(self.sbom_data['components']):
                if 'type' not in component:
                    issues.append(f"Component {idx}: Missing 'type' field")
                    passed = False
                elif component['type'] not in ['application', 'framework', 'library', 'container', 'operating-system', 'device', 'firmware', 'file']:
                    issues.append(f"Component {idx}: Invalid type '{component['type']}'")
                    passed = False
        
        return {
            'validator': 'CycloneDX Schema',
            'passed': passed,
            'issues': issues
        }
    
    def validate_signatures(self) -> Dict:
        """Validate embedded signatures"""
        if 'signatures' not in self.sbom_data:
            return {
                'validator': 'Signatures',
                'passed': False,
                'issues': ['No signatures found in SBOM']
            }
        
        signatures = self.sbom_data['signatures']
        
        if len(signatures) == 0:
            return {
                'validator': 'Signatures',
                'passed': False,
                'issues': ['Signatures array is empty']
            }
        
        issues = []
        for idx, sig in enumerate(signatures):
            if 'algorithm' not in sig:
                issues.append(f"Signature {idx}: Missing algorithm")
            if 'value' not in sig:
                issues.append(f"Signature {idx}: Missing signature value")
        
        return {
            'validator': 'Signatures',
            'passed': len(issues) == 0,
            'issues': issues,
            'signature_count': len(signatures)
        }
