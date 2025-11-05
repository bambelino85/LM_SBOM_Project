"""
Custom component metadata parser supporting CSV, JSON, and XML formats
"""

import csv
import json
import os
from pathlib import Path
from typing import Dict, List, Optional
import xml.etree.ElementTree as ET


class MetadataParser:
    """Parse custom component metadata from various formats"""
    
    def __init__(self, project_path: str, metadata_file: Optional[str] = None):
        self.project_path = Path(project_path)
        self.metadata_file = metadata_file
        
    def parse(self) -> List[Dict]:
        """Parse metadata and return list of components"""
        
        # Try to find metadata file if not specified
        if not self.metadata_file:
            self.metadata_file = self._find_metadata_file()
        
        if not self.metadata_file:
            # No metadata file, scan project for basic info
            return self._scan_project()
        
        metadata_path = Path(self.metadata_file)
        
        if not metadata_path.exists():
            print(f"Warning: Metadata file not found: {self.metadata_file}")
            return []
        
        # Parse based on file extension
        ext = metadata_path.suffix.lower()
        
        if ext == '.csv':
            return self._parse_csv(metadata_path)
        elif ext == '.json':
            return self._parse_json(metadata_path)
        elif ext == '.xml':
            return self._parse_xml(metadata_path)
        else:
            print(f"Warning: Unsupported metadata format: {ext}")
            return []
    
    def _find_metadata_file(self) -> Optional[str]:
        """Try to auto-detect metadata file"""
        candidates = [
            'components.csv',
            'components.json',
            'components.xml',
            'metadata.csv',
            'metadata.json',
            'metadata.xml'
        ]
        
        for candidate in candidates:
            full_path = self.project_path / candidate
            if full_path.exists():
                return str(full_path)
        
        return None
    
    def _parse_csv(self, file_path: Path) -> List[Dict]:
        """Parse CSV metadata file"""
        components = []
        
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                component = {
                    'name': row.get('name', ''),
                    'version': row.get('version', '1.0.0'),
                    'type': row.get('type', 'library'),
                    'description': row.get('description', ''),
                    'author': row.get('author', ''),
                    'license': row.get('license', 'Unknown'),
                    'dependencies': row.get('dependencies', '').split(';') if row.get('dependencies') else []
                }
                components.append(component)
        
        return components
    
    def _parse_json(self, file_path: Path) -> List[Dict]:
        """Parse JSON metadata file"""
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        # Support both array and object format
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and 'components' in data:
            return data['components']
        else:
            return []
    
    def _parse_xml(self, file_path: Path) -> List[Dict]:
        """Parse XML metadata file (CycloneDX-compatible)"""
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        components = []
        
        # Handle namespace
        ns = {'': 'http://cyclonedx.org/schema/bom/1.4'}
        
        # Find all component elements
        for comp_elem in root.findall('.//component', ns) or root.findall('.//component'):
            component = {
                'name': comp_elem.get('name', ''),
                'version': comp_elem.findtext('version', '1.0.0'),
                'type': comp_elem.get('type', 'library'),
                'description': comp_elem.findtext('description', ''),
                'license': self._extract_license(comp_elem),
                'dependencies': []
            }
            components.append(component)
        
        return components
    
    def _extract_license(self, element: ET.Element) -> str:
        """Extract license information from XML element"""
        licenses_elem = element.find('licenses')
        if licenses_elem is not None:
            license_elem = licenses_elem.find('license')
            if license_elem is not None:
                license_id = license_elem.findtext('id')
                license_name = license_elem.findtext('name')
                return license_id or license_name or 'Unknown'
        return 'Unknown'
    
    def _scan_project(self) -> List[Dict]:
        """Scan project directory for basic component information"""
        components = []
        
        # Look for C/C++ source files and infer components
        for root, dirs, files in os.walk(self.project_path):
            # Skip hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            h_files = [f for f in files if f.endswith(('.h', '.hpp'))]
            c_files = [f for f in files if f.endswith(('.c', '.cpp', '.cc'))]
            
            if h_files or c_files:
                # Infer component name from directory
                rel_path = Path(root).relative_to(self.project_path)
                component_name = rel_path.name if rel_path.name != '.' else 'main'
                
                component = {
                    'name': component_name,
                    'version': '1.0.0',
                    'type': 'library' if component_name != 'main' else 'application',
                    'description': f'Custom component: {component_name}',
                    'author': 'Internal',
                    'license': 'Proprietary',
                    'files': len(h_files) + len(c_files)
                }
                components.append(component)
        
        return components
