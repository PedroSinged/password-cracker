# CLAUDE.md

Guia para o Claude Code (e outros contribuidores) trabalharem neste repositório.

## O que é o projeto

**Password Cracker** — ferramenta **educacional** de quebra de hashes de senha em
Python (estudo de criptografia, CTFs e testes de segurança autorizados). Status: `v0.5`.

Autor: Pedro Trindade (@PedroSinged) — github.com/PedroSinged/password-cracker

## Layout

| Arquivo | Responsabilidade |
|---|---|
| `main.py` | CLI (argparse); orquestra tudo e mostra a barra de progresso |
| `banner.py` | ASCII art + `print_banner()`, constante `VERSION` |
| `hasher.py` | `HashDetector` — registro `ALGORITMOS`, `detect_hash_type()`, `tipos_possiveis()`, `hash_password()` (estáticos); MD4 puro para NTLM |
| `wordlist_crack.py` | `WordlistCracker` — ataque de dicionário multi-thread |
| `brute_force.py` | `BruteForceCracker` — força bruta multi-thread |
| `reporter.py` | `Reporter` — relatórios JSON e HTML em `results/` |
| `requirements.txt` | `argon2-cffi`, `bcrypt` (ainda não usados no código) |
| `results/` | Relatórios gerados (`resultado_<timestamp>.{json,html}`) |
| `wordlists/` | Arquivos de wordlist para o modo dicionário |

## Como rodar

```bash
python main.py --hash "<HASH>" [--type md5|sha1|sha256|sha512] \
               (--wordlist <arquivo> | --brute) \
               [--threads N] [--min-length N] [--max-length N] [--charset "abc123"]
```

Exemplo: `python main.py --hash "900150983cd24fb0d6963f7d28e17f72" --type md5 --brute --threads 4`

Não há suíte de testes automatizada. Para validar mudanças, gere um hash conhecido
com `HashDetector.hash_password()` e confirme que o cracker o encontra.

## Skill obrigatória

Antes de criar qualquer novo arquivo `.py` (ou reestruturar um existente),
invoque a skill **`python-senior`** e siga o checklist dela.

## Convenções do código

- **Português** em comentários, docstrings e mensagens ao usuário.
- Somente biblioteca padrão no código atual (`hashlib`, `argparse`, `threading`,
  `queue`). Ao introduzir `argon2-cffi`/`bcrypt`, faça em `hasher.py`.
- Tipos de hash suportados: `md5`, `sha1`, `sha256`, `sha512`, `ntlm`,
  `md5_md5`, `sha1_md5`. A fonte canônica é o dict `HashDetector.ALGORITMOS`
  em `hasher.py` (nome → função `(senha: str) -> digest hex`); `TIPOS_VALIDOS`
  no `main.py` é só `list(HashDetector.ALGORITMOS)`. Para adicionar um algoritmo,
  registre em `ALGORITMOS` **e** em `COMPRIMENTOS` no `hasher.py` — mais nada.
- `detect_hash_type` dá o palpite pelo comprimento; `tipos_possiveis` lista todos
  os tipos com aquele comprimento (o `main.py` avisa quando é ambíguo).
- NTLM = MD4 (RFC 1320) da senha em UTF-16-LE. O MD4 é implementado à mão em
  `hasher.py` (`_md4`) porque o OpenSSL 3 o removeu do `hashlib`.
- Hashes comparados sempre em minúsculas (`target_hash.lower()`); todo digest
  do registro já sai em minúsculas.

## Padrão de concorrência (importante)

`WordlistCracker` e `BruteForceCracker` seguem a mesma estrutura:

- `Queue` de candidatos + `Lock` protegendo `self.attempts`, `self.found`, `self.result`.
- Threads `daemon`; o produtor enfileira `num_threads` sentinelas `None` no fim.
- Workers saem do loop ao ver `None` **ou** `self.found` — **sem** `queue.task_done()`
  / `queue.join()`.
- **Não reintroduza `queue.join()`**: quando um worker acha a senha e sai, sobra um
  sentinela `None` sem consumir e o `join()` trava para sempre (bug já corrigido).
- `crack()` retorna sempre a tupla `(senha | None, tentativas, tempo_decorrido)`.

## Relatórios

`Reporter.generate_json()` / `generate_html()` recebem
`(target_hash, hash_type, password, attempts, elapsed_time)` e salvam em `results/`
com nome `resultado_<YYYY-MM-DD_HH-MM-SS>.<ext>`. JSON:
`{hash, tipo, senha_encontrada, tentativas, tempo, status, timestamp}` —
`status` é `"SUCESSO"` se houver senha, senão `"FALHA"`.

## Ao mudar de versão

Atualize `VERSION` em `banner.py` **e** o "Status" no `README.md`.
