import hashlib

def hash_file(filepath: str, block_size: int = 65536) -> dict:
    """Calculates MD5 and SHA256 hashes for a given file."""
    hasher_md5 = hashlib.md5()
    hasher_sha256 = hashlib.sha256()

    try:
        with open(filepath, 'rb') as f:
            for buf in iter(lambda: f.read(block_size), b''):
                hasher_md5.update(buf)
                hasher_sha256.update(buf)
                
        return {
            "md5": hasher_md5.hexdigest(),
            "sha256": hasher_sha256.hexdigest()
        }
    except Exception as e:
        return {"error": str(e)}
