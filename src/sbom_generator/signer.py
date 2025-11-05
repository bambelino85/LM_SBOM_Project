"""
PKI-based SBOM signing using OpenSSL with CNSA 1.0 compliant algorithms
"""

import json
import base64
import hashlib
from pathlib import Path
from typing import Dict, Optional
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding
from cryptography.hazmat.backends import default_backend
from cryptography.exceptions import InvalidSignature


class SBOMSigner:
    """Sign SBOMs using PKI with CNSA 1.0 compliant algorithms"""
    
    SUPPORTED_ALGORITHMS = {
        'RSA-3072': {'key_size': 3072, 'type': 'rsa'},
        'RSA-4096': {'key_size': 4096, 'type': 'rsa'},
        'ECDSA-P384': {'curve': ec.SECP384R1(), 'type': 'ec'}
    }
    
    def __init__(self, key_path: str, algorithm: str = 'RSA-3072'):
        self.key_path = Path(key_path)
        self.algorithm = algorithm
        
        if algorithm not in self.SUPPORTED_ALGORITHMS:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        self.private_key = self._load_private_key()
    
    def _load_private_key(self):
        """Load private key from file"""
        if not self.key_path.exists():
            raise FileNotFoundError(f"Private key not found: {self.key_path}")
        
        with open(self.key_path, 'rb') as key_file:
            private_key = serialization.load_pem_private_key(
                key_file.read(),
                password=None,
                backend=default_backend()
            )
        
        return private_key
    
    def sign(self, sbom_file: str) -> Dict:
        """Sign SBOM file and embed signature"""
        
        with open(sbom_file, 'r') as f:
            sbom_data = json.load(f)
        
        # Create canonical representation for signing
        canonical_sbom = self._canonicalize(sbom_data)
        
        # Sign the canonical SBOM
        signature = self._create_signature(canonical_sbom)
        
        # Embed signature in SBOM
        if 'signatures' not in sbom_data:
            sbom_data['signatures'] = []
        
        signature_entry = {
            'algorithm': self.algorithm,
            'publicKey': {
                'kty': self._get_key_type(),
                'value': self._export_public_key()
            },
            'value': base64.b64encode(signature).decode('utf-8')
        }
        
        sbom_data['signatures'].append(signature_entry)
        
        return sbom_data
    
    def _canonicalize(self, sbom_data: Dict) -> bytes:
        """Create canonical representation of SBOM for signing"""
        # Remove any existing signatures
        sbom_copy = sbom_data.copy()
        sbom_copy.pop('signatures', None)
        
        # Create deterministic JSON
        canonical_json = json.dumps(sbom_copy, sort_keys=True, separators=(',', ':'))
        return canonical_json.encode('utf-8')
    
    def _create_signature(self, data: bytes) -> bytes:
        """Create cryptographic signature"""
        algo_config = self.SUPPORTED_ALGORITHMS[self.algorithm]
        
        if algo_config['type'] == 'rsa':
            signature = self.private_key.sign(
                data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA384()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA384()
            )
        elif algo_config['type'] == 'ec':
            signature = self.private_key.sign(
                data,
                ec.ECDSA(hashes.SHA384())
            )
        else:
            raise ValueError(f"Unsupported key type: {algo_config['type']}")
        
        return signature
    
    def _get_key_type(self) -> str:
        """Get key type identifier"""
        algo_config = self.SUPPORTED_ALGORITHMS[self.algorithm]
        if algo_config['type'] == 'rsa':
            return 'RSA'
        elif algo_config['type'] == 'ec':
            return 'EC'
        return 'Unknown'
    
    def _export_public_key(self) -> str:
        """Export public key as base64 PEM"""
        public_key = self.private_key.public_key()
        pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        return base64.b64encode(pem).decode('utf-8')
    
    @staticmethod
    def generate_key_pair(algorithm: str, output_dir: str = 'keys'):
        """Generate new key pair for signing"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if algorithm not in SBOMSigner.SUPPORTED_ALGORITHMS:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        algo_config = SBOMSigner.SUPPORTED_ALGORITHMS[algorithm]
        
        # Generate private key
        if algo_config['type'] == 'rsa':
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=algo_config['key_size'],
                backend=default_backend()
            )
        elif algo_config['type'] == 'ec':
            private_key = ec.generate_private_key(
                algo_config['curve'],
                backend=default_backend()
            )
        else:
            raise ValueError(f"Unsupported key type")
        
        # Save private key
        private_path = output_path / 'private.pem'
        with open(private_path, 'wb') as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            ))
        
        # Save public key
        public_key = private_key.public_key()
        public_path = output_path / 'public.pem'
        with open(public_path, 'wb') as f:
            f.write(public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            ))
        
        print(f"Generated {algorithm} key pair:")
        print(f"  Private: {private_path}")
        print(f"  Public: {public_path}")
        
        return str(private_path), str(public_path)
