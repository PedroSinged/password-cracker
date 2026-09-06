import hashlib

class HashDetector:
    @staticmethod
    def detect_hash_type(hash_string):
        """Detecta o tipo de hash baseado no comprimento"""
        hash_len = len(hash_string)
        
        if hash_len == 32:
            return "md5"
        elif hash_len == 40:
            return "sha1"
        elif hash_len == 64:
            return "sha256"
        elif hash_len == 128:
            return "sha512"
        else:
            return "unknown"
    
    @staticmethod
    def hash_password(password, hash_type):
        """Gera hash de uma senha"""
        password_bytes = password.encode('utf-8')
        
        if hash_type == "md5":
            return hashlib.md5(password_bytes).hexdigest()
        elif hash_type == "sha1":
            return hashlib.sha1(password_bytes).hexdigest()
        elif hash_type == "sha256":
            return hashlib.sha256(password_bytes).hexdigest()
        elif hash_type == "sha512":
            return hashlib.sha512(password_bytes).hexdigest()
        else:
            return None