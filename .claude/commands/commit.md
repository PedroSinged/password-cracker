---
description: Cria commits semânticos e atômicos (feat/fix/imprv...), com git pull antes e git push no final
---

Você vai preparar e criar um ou mais commits para as mudanças atuais do repositório.

## Regras

1. **Sempre `git pull` antes de commitar.** Rode `git pull origin <branch-atual>`
   antes de qualquer commit. Se houver conflito, pare e me avise — não tente
   resolver sozinho.
2. **Commits atômicos.** Uma mudança lógica por commit. Se o working tree tem
   alterações não relacionadas, faça `git add` seletivo (por arquivo ou por hunk)
   e crie vários commits, um para cada assunto.
3. **Mensagens semânticas** no formato `<tipo>: <resumo no imperativo>`.
   - `feat:` nova funcionalidade
   - `fix:` correção de bug
   - `imprv:` melhoria em algo que já existe (refatoração visível, performance, UX)
   - `docs:` documentação (README, CLAUDE.md, comentários)
   - `chore:` build, deps, config, arquivos auxiliares
   - `test:` testes
   - `refactor:` refatoração interna sem mudança de comportamento
   - Resumo em minúscula, sem ponto final, ≤ 72 caracteres.
   - Corpo opcional (linha em branco + explicação do *porquê*) quando não for óbvio.
4. Não commitar `results/`, `__pycache__/`, nem segredos. Se aparecerem no diff,
   me avise antes.
5. **Push no final.** Depois de criar todos os commits, rode
   `git push origin <branch-atual>`. Se o push for rejeitado (remoto à frente),
   rode `git pull origin <branch>`, pare e me avise se houver conflito; caso
   contrário refaça o push.

## Passos

1. `git status` e `git diff` (staged e unstaged) para entender todas as mudanças.
2. `git branch --show-current` e então `git pull origin <branch>`.
3. Agrupar as mudanças em unidades atômicas. Me mostrar o plano de commits
   (quais arquivos/hunks em cada um e a mensagem proposta) antes de executar.
4. Para cada unidade: `git add` seletivo → `git commit -m "..."`.
5. `git push origin <branch>`.
6. Ao final, `git log --oneline -n <qtd>` mostrando o que foi criado e enviado.

## Atribuição

Toda mensagem de commit termina com:

```
Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
```
