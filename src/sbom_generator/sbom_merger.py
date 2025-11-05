"""
Merge SBOM outputs from multiple tools with custom component data
"""

import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional


class SBOMMerger:
    """Merge SBOMs from different sources into unified CycloneDX format"""
    
    def __init__(self):
        self.spec_version = "1.4"
        self.version = 1
    
    def merge(self, tool_outputs: List[Optional[Dict]], custom_components: List[Dict], output_format: str = 'json') -> Dict:
        """Merge tool outputs and custom components into single SBOM"""
        
        # Create base SBOM structure (CycloneDX format)
        merged_sbom = self._create_base_sbom()
        
        # Collect all components
        all_components = []
        component_refs = set()
        
        # Add components from tool outputs
        for tool_output in tool_outputs:
            if tool_output and 'components' in tool_output:
                for comp in tool_output['components']:
                    comp_ref = self._get_component_ref(comp)
                    if comp_ref not in component_refs:
                        all_components.append(comp)
                        component_refs.add(comp_ref)
        
        # Add custom components
        for custom_comp in custom_components:
            cyclone_comp = self._convert_custom_to_cyclonedx(custom_comp)
            comp_ref = self._get_component_ref(cyclone_comp)
            if comp_ref not in component_refs:
                all_components.append(cyclone_comp)
                component_refs.add(comp_ref)
        
        merged_sbom['components'] = all_components
        
        # Add metadata
        merged_sbom['metadata']['component'] = {
            'type': 'application',
            'name': 'custom-application',
            'version': '1.0.0'
        }
        
        merged_sbom['metadata']['properties'] = [
            {
                'name': 'custom:components',
                'value': str(len(custom_components))
            },
            {
                'name': 'tool:sources',
                'value': str(len([t for t in tool_outputs if t]))
            }
        ]
        
        return merged_sbom
    
    def _create_base_sbom(self) -> Dict:
        """Create base CycloneDX SBOM structure"""
        return {
            'bomFormat': 'CycloneDX',
            'specVersion': self.spec_version,
            'serialNumber': f'urn:uuid:{uuid.uuid4()}',
            'version': self.version,
            'metadata': {
                'timestamp': datetime.utcnow().isoformat() + 'Z',
                'tools': [
                    {
                        'vendor': 'SBOM Generator',
                        'name': 'Custom SBOM Generator',
                        'version': '1.0.0'
                    }
                ]
            },
            'components': []
        }
    
    def _convert_custom_to_cyclonedx(self, custom_comp: Dict) -> Dict:
        """Convert custom component format to CycloneDX"""
        cyclone_comp = {
            'type': custom_comp.get('type', 'library'),
            'name': custom_comp.get('name', 'unknown'),
            'version': custom_comp.get('version', '0.0.0'),
            'bom-ref': f"{custom_comp.get('name', 'unknown')}@{custom_comp.get('version', '0.0.0')}"
        }
        
        # Add optional fields
        if custom_comp.get('description'):
            cyclone_comp['description'] = custom_comp['description']
        
        if custom_comp.get('author'):
            cyclone_comp['author'] = custom_comp['author']
        
        if custom_comp.get('license'):
            cyclone_comp['licenses'] = [
                {
                    'license': {
                        'name': custom_comp['license']
                    }
                }
            ]
        
        # Add custom properties
        properties = []
        if custom_comp.get('files'):
            properties.append({
                'name': 'custom:file_count',
                'value': str(custom_comp['files'])
            })
        
        properties.append({
            'name': 'custom:source',
            'value': 'internal'
        })
        
        if properties:
            cyclone_comp['properties'] = properties
        
        return cyclone_comp
    
    def _get_component_ref(self, component: Dict) -> str:
        """Get unique reference for component"""
        name = component.get('name', 'unknown')
        version = component.get('version', '0.0.0')
        return f"{name}@{version}"
