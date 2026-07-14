from pypdf import PdfReader
from utils.logger import setup_logger

logger = setup_logger(__name__)

class PDFScanner:
    def scan_file(self, filepath: str) -> dict:
        try:
            reader = PdfReader(filepath)
            suspicious_elements = []

            for i, page in enumerate(reader.pages):
                if "/Annots" in page:
                    annots = page["/Annots"]
                    if hasattr(annots, "get_object"):
                        annots_obj = annots.get_object()
                    else:
                        annots_obj = annots

                    # Sometimes annots is a list, sometimes a DictionaryObject
                    if isinstance(annots_obj, list):
                        for annot in annots_obj:
                            self._check_annot(annot.get_object(), suspicious_elements, i)
                    elif isinstance(annots_obj, dict):
                        self._check_annot(annots_obj, suspicious_elements, i)

            # Check PDF metadata and catalog for document-level JS
            if reader.trailer and "/Root" in reader.trailer:
                root = reader.trailer["/Root"].get_object()
                if "/Names" in root and "/JavaScript" in root["/Names"].get_object():
                    suspicious_elements.append("Document-level JavaScript")

            if suspicious_elements:
                return {
                    "status": "suspicious",
                    "reason": "embedded_code",
                    "matches": list(set(suspicious_elements))
                }

            return {"status": "clean"}

        except Exception as e:
            logger.warning(f"Failed to scan PDF {filepath} (Might be encrypted/corrupt): {e}")
            return {"status": "error", "message": str(e)}

    def _check_annot(self, annot, suspicious_elements, page_num):
        if "/A" in annot:
            action = annot["/A"].get_object()
            if "/S" in action:
                action_type = action["/S"]
                if action_type == "/JavaScript":
                    suspicious_elements.append(f"JavaScript action on page {page_num+1}")
                elif action_type == "/Launch":
                    suspicious_elements.append(f"Launch action on page {page_num+1}")
