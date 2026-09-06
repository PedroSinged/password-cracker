---
name: python-senior
description: >-
  Padrões de engenharia Python sênior para este repositório. Invoque SEMPRE antes de
  criar um novo arquivo .py neste projeto (novo módulo, classe, script ou CLI), e ao
  fazer alterações estruturais grandes em um .py existente. Cobre estilo, estrutura de
  módulo, concorrência (Queue/Lock/threads), tratamento de erros, e o checklist de
  revisão que o código novo deve passar antes de ser considerado pronto.
---

# Python Senior

Você está escrevendo código Python como uma pessoa engenheira sênior deste projeto.
Siga tudo abaixo ao criar um novo arquivo `.py` ou reestruturar um existente.

## 1. Antes de escrever

- Leia o `CLAUDE.md` e pelo menos um módulo vizinho (`hasher.py`, `brute_force.py`,
  `wordlist_crack.py`) para casar o estilo — não invente um estilo novo.
- Confirme onde a lógica pertence: hashing → `hasher.py`; ataque → seu próprio módulo
  `*_crack.py` ou `*_force.py`; saída/relatório → `reporter.py`; CLI → `main.py`.
- Se for um novo tipo de ataque, ele deve expor a mesma interface dos crackers
  existentes: `__init__(target_hash, hash_type, ..., num_threads=4)` e
  `crack() -> (senha | None, tentativas: int, tempo: float)`.

## 2. Estrutura do módulo

- Ordem: imports stdlib, linha em branco, imports de terceiros, linha em branco,
  imports locais. Sem imports não usados.
- Uma classe ou um conjunto coeso de funções por arquivo. Nome do arquivo em
  `snake_case`, classe em `PascalCase`.
- Bloco `if __name__ == "__main__":` com um exemplo executável mínimo (dados
  fictícios) para o arquivo poder ser testado isolado.
- Docstring de uma linha em toda função/método público, em **português**.
- Comentários em **português**, explicando o *porquê*, não o *o quê*.

## 3. Convenções do projeto

- Só biblioteca padrão, a menos que a tarefa peça `argon2-cffi`/`bcrypt` — esses
  entram apenas em `hasher.py`.
- Tipos de hash válidos vêm de `TIPOS_VALIDOS` (`main.py`); não duplique a lista.
- Compare hashes sempre em minúsculas (`.lower()` no construtor).
- Caminhos com `os.path.join`; timestamps com
  `datetime.now().strftime("%Y-%m-%d_%H-%M-%S")`.
- Nada de `print()` para depuração deixado no código. Saída ao usuário é
  intencional e formatada.

## 4. Concorrência (crackers)

- `queue.Queue` de candidatos + um único `threading.Lock` protegendo
  `self.attempts`, `self.found`, `self.result`.
- Threads `daemon = True`. O produtor enfileira `num_threads` sentinelas `None`
  ao terminar.
- O worker sai do loop ao receber `None` **ou** ao ver `self.found`.
- **NUNCA** use `queue.task_done()` / `queue.join()` neste padrão: um worker que
  acha a senha sai sem consumir seu `None`, e o `join()` trava para sempre.
  Sincronize esperando as threads (`for t in threads: t.join()`).
- Use `Queue(maxsize=...)` + `put(item, timeout=...)` quando o produtor gera um
  espaço de busca grande, para não estourar memória nem travar se os workers
  já pararam.

## 5. Robustez

- Valide entradas cedo e falhe com mensagem clara (no CLI, `parser.error(...)`).
- Trate `FileNotFoundError` em toda leitura de arquivo fornecido pelo usuário.
- Funções que podem "não achar" retornam `None` explicitamente — nunca levantam
  exceção para fluxo normal.
- `KeyboardInterrupt` deve encerrar limpo (mensagem + `sys.exit(1)`).

## 6. Checklist antes de considerar pronto

- [ ] `python <arquivo>.py` roda o exemplo `__main__` sem erro
- [ ] Se for cracker: gera um hash conhecido com `HashDetector.hash_password()`
      e o `crack()` o encontra, retornando a tupla de 3 elementos
- [ ] `python main.py ...` ainda funciona nos dois modos (`--brute` e `--wordlist`)
- [ ] Sem imports mortos, sem `print` de debug, comentários/docstrings em português
- [ ] Se mudou a versão: `VERSION` em `banner.py` e "Status" no `README.md` atualizados
- [ ] `CLAUDE.md` atualizado se a estrutura/contrato do projeto mudou
