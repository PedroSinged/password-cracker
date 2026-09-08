# Password Cracker

Ferramenta **educacional** de quebra de hashes de senha, escrita em Python.
Feita para estudo de criptografia, CTFs e testes de segurança **autorizados**.

> ⚠️ Use apenas em hashes seus ou com permissão explícita. O autor não se
> responsabiliza por uso indevido.

**Status:** `v0.6`

---

## Features

- 🔑 **Ataque de wordlist (dicionário)** — testa senhas de um arquivo de lista
- 💥 **Ataque de força bruta** — gera todas as combinações de um charset
  configurável (`min_length`, `max_length`, `charset`)
- ⚡ **Multi-threading** — divisão do trabalho entre várias threads via `Queue` + `Lock`
- 🔓 **7 algoritmos** — `md5`, `sha1`, `sha256`, `sha512`, `ntlm` (Windows/AD),
  `md5_md5` e `sha1_md5` (duplo hash, hashcat 2600 / 4700)
- 🧠 **Detecção automática de hash** pelo comprimento, com aviso quando o
  comprimento é ambíguo (ex.: `md5` × `ntlm` × `md5_md5`)
- 📊 **Barra de progresso** em tempo real (tentativas / total)
- 📁 **Relatórios automáticos** em JSON e HTML (tabela estilizada), salvos em
  `results/` com timestamp

---

## Estrutura

| Arquivo | Função |
|---|---|
| `main.py` | CLI principal, integra tudo |
| `hasher.py` | `HashDetector` — detecção e geração de hashes |
| `wordlist_crack.py` | `WordlistCracker` — ataque de dicionário multi-thread |
| `brute_force.py` | `BruteForceCracker` — ataque de força bruta multi-thread |
| `reporter.py` | `Reporter` — geração de relatórios JSON / HTML |

---

## Instalação

Requer **Python 3.8+**.

```bash
git clone https://github.com/PedroSinged/password-cracker
cd password-cracker
pip install -r requirements.txt
```

As funções principais usam apenas a biblioteca padrão (`hashlib`, `argparse`,
`threading`). Os pacotes `argon2-cffi` e `bcrypt` do `requirements.txt` são
para suporte futuro a esses algoritmos.

---

## Uso

```
python main.py --hash <HASH> [--type md5|sha1|sha256|sha512|ntlm|md5_md5|sha1_md5]
               (--wordlist <arquivo> | --brute)
               [--threads N]
               [--min-length N] [--max-length N] [--charset "abc123"]
```

### Exemplos

**Força bruta** (charset padrão: letras + números + símbolos):

```bash
python main.py --hash "900150983cd24fb0d6963f7d28e17f72" --type md5 --brute --threads 4
```

**Força bruta** com charset e tamanho customizados:

```bash
python main.py --hash "900150983cd24fb0d6963f7d28e17f72" --brute \
               --charset "abcdefghijklmnopqrstuvwxyz" --min-length 1 --max-length 5
```

**Wordlist:**

```bash
python main.py --hash "5f4dcc3b5aa765d61d8327deb882cf99" --type md5 --wordlist wordlists/rockyou.txt --threads 8
```

**NTLM** (hash de senha do Windows / Active Directory — 32 hex, igual ao md5):

```bash
python main.py --hash "8846f7eaee8fb117ad06bdd830b7586c" --type ntlm --wordlist wordlists/rockyou.txt
```

**Sem `--type`** (detecção automática pelo comprimento do hash):

```bash
python main.py --hash "5f4dcc3b5aa765d61d8327deb882cf99" --brute
```

### Saída

```
============================================================
  PASSWORD CRACKER
============================================================
  Hash alvo : 900150983cd24fb0d6963f7d28e17f72
  Tipo      : md5
  Modo      : forca bruta
  Threads   : 4
============================================================

[########################----------------]  60.0%  (12500 tentativas)

============================================================
  [OK] SENHA ENCONTRADA: abc
  Tentativas : 731
  Tempo      : 0.01 segundos
============================================================

  Relatorio JSON : results\resultado_2026-09-06_18-21-07.json
  Relatorio HTML : results\resultado_2026-09-06_18-21-07.html
```

---

## Relatórios

Cada execução gera dois arquivos em `results/`:

- **JSON** — `{hash, tipo, senha_encontrada, tentativas, tempo, status, timestamp}`
- **HTML** — tabela estilizada com timestamp e informações do cracker

---

## Autor

**Pedro Trindade**
GitHub: [github.com/PedroSinged/password-cracker](https://github.com/PedroSinged/password-cracker)
