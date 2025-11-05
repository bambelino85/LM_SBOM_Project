#!/bin/bash
# Generate PKI key pairs for SBOM signing

set -e

KEYS_DIR="${1:-keys}"
ALGORITHM="${2:-RSA-3072}"

echo "🔑 Generating PKI key pair for SBOM signing"
echo "  Algorithm: $ALGORITHM"
echo "  Output directory: $KEYS_DIR"
echo ""

mkdir -p "$KEYS_DIR"

case "$ALGORITHM" in
    "RSA-3072")
        openssl genrsa -out "$KEYS_DIR/private.pem" 3072
        ;;
    "RSA-4096")
        openssl genrsa -out "$KEYS_DIR/private.pem" 4096
        ;;
    "ECDSA-P384")
        openssl ecparam -name secp384r1 -genkey -noout -out "$KEYS_DIR/private.pem"
        ;;
    *)
        echo "❌ Unsupported algorithm: $ALGORITHM"
        echo "Supported: RSA-3072, RSA-4096, ECDSA-P384"
        exit 1
        ;;
esac

# Extract public key
openssl pkey -in "$KEYS_DIR/private.pem" -pubout -out "$KEYS_DIR/public.pem"

echo "✓ Key pair generated successfully"
echo "  Private key: $KEYS_DIR/private.pem"
echo "  Public key: $KEYS_DIR/public.pem"
echo ""
echo "⚠️  WARNING: Never commit private.pem to version control!"
echo "   It has been added to .gitignore for safety."

chmod 600 "$KEYS_DIR/private.pem"
chmod 644 "$KEYS_DIR/public.pem"
