import hashlib
import struct


def _md4(data):
    """Implementação pura de MD4 (RFC 1320)

    Necessária porque o OpenSSL 3 removeu o MD4 do `hashlib` na maioria das
    distribuições, e o MD4 é a base do NTLM.
    """
    def rotl(x, n):
        x &= 0xFFFFFFFF
        return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF

    msg = bytearray(data)
    tamanho_bits = (8 * len(data)) & 0xFFFFFFFFFFFFFFFF
    msg.append(0x80)
    while len(msg) % 64 != 56:
        msg.append(0)
    msg += struct.pack("<Q", tamanho_bits)

    a, b, c, d = 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476

    def f(x, y, z):
        return (x & y) | (~x & z)

    def g(x, y, z):
        return (x & y) | (x & z) | (y & z)

    def h(x, y, z):
        return x ^ y ^ z

    for i in range(0, len(msg), 64):
        x = list(struct.unpack("<16I", msg[i:i + 64]))
        aa, bb, cc, dd = a, b, c, d

        # Rodada 1 (F)
        for k in (0, 4, 8, 12):
            a = rotl(a + f(b, c, d) + x[k], 3)
            d = rotl(d + f(a, b, c) + x[k + 1], 7)
            c = rotl(c + f(d, a, b) + x[k + 2], 11)
            b = rotl(b + f(c, d, a) + x[k + 3], 19)

        # Rodada 2 (G)
        for k in (0, 1, 2, 3):
            a = rotl(a + g(b, c, d) + x[k] + 0x5A827999, 3)
            d = rotl(d + g(a, b, c) + x[k + 4] + 0x5A827999, 5)
            c = rotl(c + g(d, a, b) + x[k + 8] + 0x5A827999, 9)
            b = rotl(b + g(c, d, a) + x[k + 12] + 0x5A827999, 13)

        # Rodada 3 (H)
        for k in (0, 2, 1, 3):
            a = rotl(a + h(b, c, d) + x[k] + 0x6ED9EBA1, 3)
            d = rotl(d + h(a, b, c) + x[k + 8] + 0x6ED9EBA1, 9)
            c = rotl(c + h(d, a, b) + x[k + 4] + 0x6ED9EBA1, 11)
            b = rotl(b + h(c, d, a) + x[k + 12] + 0x6ED9EBA1, 15)

        a = (a + aa) & 0xFFFFFFFF
        b = (b + bb) & 0xFFFFFFFF
        c = (c + cc) & 0xFFFFFFFF
        d = (d + dd) & 0xFFFFFFFF

    return struct.pack("<4I", a, b, c, d)


def _ntlm(password):
    """Hash NTLM: MD4 da senha codificada em UTF-16-LE (usado em Windows/AD)"""
    return _md4(password.encode("utf-16-le")).hex()


def _md5_md5(password):
    """md5(md5($senha)) com o hash interno em hexadecimal (hashcat modo 2600)"""
    interno = hashlib.md5(password.encode("utf-8")).hexdigest()
    return hashlib.md5(interno.encode("ascii")).hexdigest()


def _sha1_md5(password):
    """sha1(md5($senha)) com o hash interno em hexadecimal (hashcat modo 4700)"""
    interno = hashlib.md5(password.encode("utf-8")).hexdigest()
    return hashlib.sha1(interno.encode("ascii")).hexdigest()


class HashDetector:
    # Registro de algoritmos: nome -> função(senha: str) -> digest hexadecimal.
    # É a fonte única da verdade; `TIPOS_VALIDOS` no main.py deriva daqui.
    ALGORITMOS = {
        "md5": lambda p: hashlib.md5(p.encode("utf-8")).hexdigest(),
        "sha1": lambda p: hashlib.sha1(p.encode("utf-8")).hexdigest(),
        "sha256": lambda p: hashlib.sha256(p.encode("utf-8")).hexdigest(),
        "sha512": lambda p: hashlib.sha512(p.encode("utf-8")).hexdigest(),
        "ntlm": _ntlm,
        "md5_md5": _md5_md5,
        "sha1_md5": _sha1_md5,
    }

    # Comprimento (em caracteres hex) do digest de cada algoritmo.
    # A ordem importa: o primeiro de cada comprimento é o palpite padrão.
    COMPRIMENTOS = {
        "md5": 32,
        "sha1": 40,
        "sha256": 64,
        "sha512": 128,
        "ntlm": 32,
        "md5_md5": 32,
        "sha1_md5": 40,
    }

    @staticmethod
    def tipos_possiveis(hash_string):
        """Lista todos os tipos cujo digest bate com o comprimento do hash informado"""
        n = len(hash_string.strip())
        return [t for t, c in HashDetector.COMPRIMENTOS.items() if c == n]

    @staticmethod
    def detect_hash_type(hash_string):
        """Detecta o tipo de hash mais provável pelo comprimento ('unknown' se nenhum bate)"""
        possiveis = HashDetector.tipos_possiveis(hash_string)
        return possiveis[0] if possiveis else "unknown"

    @staticmethod
    def hash_password(password, hash_type):
        """Gera o hash de uma senha no algoritmo indicado (None se desconhecido)"""
        gerador = HashDetector.ALGORITMOS.get(hash_type)
        if gerador is None:
            return None
        return gerador(password)


if __name__ == "__main__":
    # Autoteste com vetores conhecidos
    assert _md4(b"").hex() == "31d6cfe0d16ae931b73c59d7e0c089c0"
    assert _md4(b"abc").hex() == "a448017aaf21d8525fc10ae87aa6729d"
    # NTLM da senha vazia é um valor famoso
    assert HashDetector.hash_password("", "ntlm") == "31d6cfe0d16ae931b73c59d7e0c089c0"

    for tipo in HashDetector.ALGORITMOS:
        print(f"{tipo:10} 'abc' -> {HashDetector.hash_password('abc', tipo)}")

    print("\nDeteccao:")
    for exemplo in ("900150983cd24fb0d6963f7d28e17f72",
                    "a9993e364706816aba3e25717850c26c9cd0d89d"):
        print(f"  {exemplo} -> {HashDetector.detect_hash_type(exemplo)} "
              f"(possiveis: {HashDetector.tipos_possiveis(exemplo)})")

    print("\nOK - autoteste passou")
