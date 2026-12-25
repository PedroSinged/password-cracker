"""Testes automatizados do Password Cracker.

Rodar com:  pytest -v
Os testes não dependem de rede nem de arquivos externos (a wordlist é criada
em um diretório temporário pelo próprio teste).
"""

import hashlib

import pytest

from hasher import HashDetector, _ntlm, _md4
from wordlist_crack import WordlistCracker
from brute_force import BruteForceCracker
from reporter import Reporter


# --------------------------------------------------------------------------- #
# hasher.py — geração de hashes
# --------------------------------------------------------------------------- #

class TestHashGeneration:
    def test_md5_bate_com_hashlib(self):
        assert HashDetector.hash_password("abc", "md5") == hashlib.md5(b"abc").hexdigest()

    def test_sha1_bate_com_hashlib(self):
        assert HashDetector.hash_password("abc", "sha1") == hashlib.sha1(b"abc").hexdigest()

    def test_sha256_bate_com_hashlib(self):
        assert HashDetector.hash_password("abc", "sha256") == hashlib.sha256(b"abc").hexdigest()

    def test_sha512_bate_com_hashlib(self):
        assert HashDetector.hash_password("abc", "sha512") == hashlib.sha512(b"abc").hexdigest()

    def test_tipo_desconhecido_retorna_none(self):
        assert HashDetector.hash_password("abc", "nao_existe") is None

    def test_todos_os_algoritmos_geram_digest_do_tamanho_esperado(self):
        for tipo, comprimento in HashDetector.COMPRIMENTOS.items():
            assert len(HashDetector.hash_password("senha", tipo)) == comprimento


class TestMD4eNTLM:
    @pytest.mark.parametrize("entrada,esperado", [
        (b"", "31d6cfe0d16ae931b73c59d7e0c089c0"),
        (b"abc", "a448017aaf21d8525fc10ae87aa6729d"),
    ])
    def test_md4_vetores_conhecidos(self, entrada, esperado):
        # Vetores de teste oficiais da RFC 1320
        assert _md4(entrada).hex() == esperado

    def test_ntlm_senha_vazia(self):
        # NTLM da senha vazia é um valor famoso em pentest de AD
        assert _ntlm("") == "31d6cfe0d16ae931b73c59d7e0c089c0"

    def test_ntlm_senha_conhecida(self):
        # NTLM de "password"
        assert _ntlm("password") == "8846f7eaee8fb117ad06bdd830b7586c"


class TestHashesEncadeados:
    def test_md5_md5(self):
        interno = hashlib.md5(b"abc").hexdigest()
        esperado = hashlib.md5(interno.encode("ascii")).hexdigest()
        assert HashDetector.hash_password("abc", "md5_md5") == esperado

    def test_sha1_md5(self):
        interno = hashlib.md5(b"abc").hexdigest()
        esperado = hashlib.sha1(interno.encode("ascii")).hexdigest()
        assert HashDetector.hash_password("abc", "sha1_md5") == esperado


# --------------------------------------------------------------------------- #
# hasher.py — detecção de tipo pelo comprimento
# --------------------------------------------------------------------------- #

class TestHashDetection:
    def test_detecta_md5_por_comprimento(self):
        h = hashlib.md5(b"abc").hexdigest()
        assert HashDetector.detect_hash_type(h) == "md5"

    def test_detecta_sha256_por_comprimento(self):
        h = hashlib.sha256(b"abc").hexdigest()
        assert HashDetector.detect_hash_type(h) == "sha256"

    def test_comprimento_invalido_retorna_unknown(self):
        assert HashDetector.detect_hash_type("1234") == "unknown"

    def test_ignora_espacos_em_volta(self):
        h = hashlib.md5(b"abc").hexdigest()
        assert HashDetector.detect_hash_type(f"  {h}  ") == "md5"

    def test_tipos_possiveis_para_32_hex_sao_ambiguos(self):
        # 32 caracteres hex podem ser md5, ntlm ou md5_md5
        possiveis = HashDetector.tipos_possiveis("0" * 32)
        assert set(possiveis) == {"md5", "ntlm", "md5_md5"}

    def test_tipos_possiveis_para_64_hex_e_so_sha256(self):
        assert HashDetector.tipos_possiveis("0" * 64) == ["sha256"]


# --------------------------------------------------------------------------- #
# wordlist_crack.py
# --------------------------------------------------------------------------- #

@pytest.fixture
def wordlist(tmp_path):
    """Cria uma wordlist temporária com a senha 'abc' no meio."""
    arquivo = tmp_path / "wordlist.txt"
    arquivo.write_text("123\nsenha\nabc\nqwerty\n", encoding="utf-8")
    return str(arquivo)


class TestWordlistCracker:
    def test_encontra_senha_presente(self, wordlist):
        alvo = hashlib.md5(b"abc").hexdigest()
        resultado, tentativas, _ = WordlistCracker(alvo, "md5", wordlist).crack()
        assert resultado == "abc"
        assert tentativas >= 1

    def test_nao_encontra_senha_ausente(self, wordlist):
        alvo = hashlib.md5(b"nao_esta_na_lista").hexdigest()
        resultado, _, _ = WordlistCracker(alvo, "md5", wordlist).crack()
        assert resultado is None

    def test_wordlist_inexistente_retorna_none(self):
        alvo = hashlib.md5(b"abc").hexdigest()
        resultado, _, _ = WordlistCracker(alvo, "md5", "/caminho/que/nao/existe.txt").crack()
        assert resultado is None

    def test_hash_maiusculo_tambem_funciona(self, wordlist):
        # O cracker normaliza o hash alvo para minúsculas
        alvo = hashlib.md5(b"abc").hexdigest().upper()
        resultado, _, _ = WordlistCracker(alvo, "md5", wordlist).crack()
        assert resultado == "abc"

    def test_funciona_com_uma_unica_thread(self, wordlist):
        alvo = hashlib.md5(b"abc").hexdigest()
        resultado, _, _ = WordlistCracker(alvo, "md5", wordlist, num_threads=1).crack()
        assert resultado == "abc"


# --------------------------------------------------------------------------- #
# brute_force.py
# --------------------------------------------------------------------------- #

class TestBruteForceCracker:
    def test_encontra_senha_de_tres_letras_minusculas(self):
        alvo = hashlib.md5(b"abc").hexdigest()
        cracker = BruteForceCracker(
            alvo, "md5", min_length=1, max_length=3,
            charset=BruteForceCracker.CHARSET_LOWER, num_threads=4,
        )
        resultado, _, _ = cracker.crack()
        assert resultado == "abc"

    def test_encontra_senha_numerica(self):
        alvo = hashlib.md5(b"42").hexdigest()
        cracker = BruteForceCracker(
            alvo, "md5", min_length=1, max_length=2,
            charset=BruteForceCracker.CHARSET_DIGITS, num_threads=4,
        )
        resultado, _, _ = cracker.crack()
        assert resultado == "42"

    def test_nao_encontra_fora_do_espaco_de_busca(self):
        # A senha tem 4 caracteres, mas limitamos a busca a 2
        alvo = hashlib.md5(b"abcd").hexdigest()
        cracker = BruteForceCracker(
            alvo, "md5", min_length=1, max_length=2,
            charset=BruteForceCracker.CHARSET_LOWER, num_threads=4,
        )
        resultado, _, _ = cracker.crack()
        assert resultado is None

    def test_funciona_com_sha256(self):
        alvo = hashlib.sha256(b"ab").hexdigest()
        cracker = BruteForceCracker(
            alvo, "sha256", min_length=1, max_length=2,
            charset=BruteForceCracker.CHARSET_LOWER, num_threads=2,
        )
        resultado, _, _ = cracker.crack()
        assert resultado == "ab"


# --------------------------------------------------------------------------- #
# reporter.py
# --------------------------------------------------------------------------- #

class TestReporter:
    def test_gera_json_com_os_campos_certos(self, tmp_path):
        import json

        reporter = Reporter(results_dir=str(tmp_path))
        caminho = reporter.generate_json("hashalvo", "md5", "abc", 731, 0.0123)

        with open(caminho, encoding="utf-8") as f:
            dados = json.load(f)

        assert dados["hash"] == "hashalvo"
        assert dados["tipo"] == "md5"
        assert dados["senha_encontrada"] == "abc"
        assert dados["tentativas"] == 731
        assert dados["status"] == "SUCESSO"

    def test_status_falha_quando_sem_senha(self, tmp_path):
        import json

        reporter = Reporter(results_dir=str(tmp_path))
        caminho = reporter.generate_json("hashalvo", "md5", None, 999, 1.5)

        with open(caminho, encoding="utf-8") as f:
            dados = json.load(f)

        assert dados["status"] == "FALHA"
        assert dados["senha_encontrada"] is None

    def test_gera_html_valido(self, tmp_path):
        reporter = Reporter(results_dir=str(tmp_path))
        caminho = reporter.generate_html("hashalvo", "md5", "abc", 731, 0.0123)

        conteudo = open(caminho, encoding="utf-8").read()
        assert conteudo.startswith("<!DOCTYPE html>")
        assert "abc" in conteudo
        assert "SUCESSO" in conteudo
