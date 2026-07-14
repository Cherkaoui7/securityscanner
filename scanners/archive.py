import os
import zipfile
import tarfile
import tempfile
import shutil
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ArchiveScanner:
    def __init__(self):
        self.supported_extensions = ['.zip', '.tar', '.gz', '.tgz']
        self.max_extraction_size = 50 * 1024 * 1024 # 50 MB to prevent zip bombs
        self.max_files = 100

    def is_archive(self, filepath: str) -> bool:
        ext = os.path.splitext(filepath)[1].lower()
        return ext in self.supported_extensions

    def extract_archive(self, filepath: str) -> str:
        """
        Extracts an archive to a temporary directory and returns the path to that directory.
        Returns None if extraction fails or violates constraints.
        """
        temp_dir = tempfile.mkdtemp(prefix="secureshield_")
        
        try:
            if filepath.endswith('.zip'):
                with zipfile.ZipFile(filepath, 'r') as archive:
                    self._check_constraints_zip(archive)
                    archive.extractall(temp_dir)
            elif filepath.endswith('.tar') or filepath.endswith('.gz') or filepath.endswith('.tgz'):
                with tarfile.open(filepath, 'r:*') as archive:
                    self._check_constraints_tar(archive)
                    archive.extractall(temp_dir)
                    
            return temp_dir
            
        except Exception as e:
            logger.error(f"Failed to extract archive {filepath}: {e}")
            self.cleanup(temp_dir)
            return None

    def _check_constraints_zip(self, archive):
        total_size = sum(info.file_size for info in archive.infolist())
        if total_size > self.max_extraction_size:
            raise ValueError("Archive exceeds maximum extraction size")
        if len(archive.infolist()) > self.max_files:
            raise ValueError("Archive contains too many files")

    def _check_constraints_tar(self, archive):
        total_size = sum(info.size for info in archive.getmembers() if info.isreg())
        if total_size > self.max_extraction_size:
            raise ValueError("Archive exceeds maximum extraction size")
        if len(archive.getmembers()) > self.max_files:
            raise ValueError("Archive contains too many files")

    def cleanup(self, temp_dir: str):
        """Removes the temporary extraction directory."""
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except Exception as e:
                logger.error(f"Failed to cleanup temp dir {temp_dir}: {e}")
