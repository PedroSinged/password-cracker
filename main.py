import argparse
import sys
import threading
import time

from hasher import HashDetector
from wordlist_crack import WordlistCracker
from brute_force import BruteForceCracker
from reporter import Reporter
from banner import print_banner

# Tipos de hash suportados — derivados do registro de algoritmos do hasher
TIPOS_VALIDOS = list(HashDetector.ALGORITMOS)


def contar_linhas(caminho):
    """Conta quantas linhas tem o wordlist (para calcular o total do progresso)"""
    try:
        with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
            return sum(1 for _ in f)
    except FileNotFoundError:
        return 0


def calcular_total_brute(charset, min_length, max_length):
    """Calcula o número total de combinações possíveis do brute force"""
    total = 0
    for tamanho in range(min_length, max_length + 1):
        total += len(charset) ** tamanho
    return total


def desenhar_barra(tentativas, total, fim=False):
    """Desenha uma linha da barra de progresso no terminal"""
    largura_barra = 40
    fracao = min(tentativas / total, 1.0) if total > 0 else 0.0
    preenchido = int(largura_barra * fracao)
    barra = "#" * preenchido + "-" * (largura_barra - preenchido)
    fim_linha = "\n" if fim else ""
    sys.stdout.write(f"\r[{barra}] {fracao * 100:5.1f}%  ({tentativas} tentativas){fim_linha}")
    sys.stdout.flush()


def executar_com_progresso(cracker, total):
    """Roda cracker.crack() numa thread e mostra a barra de progresso na thread principal"""
    resultado = {}

    def alvo():
        resultado["dados"] = cracker.crack()

    thread_crack = threading.Thread(target=alvo)
    thread_crack.daemon = True  # permite sair com Ctrl+C sem travar
    thread_crack.start()

    # Enquanto o crack roda, atualiza a barra de progresso
    while thread_crack.is_alive():
        desenhar_barra(cracker.attempts, total)
        time.sleep(0.1)

    thread_crack.join()
    desenhar_barra(cracker.attempts, total, fim=True)  # linha final

    return resultado["dados"]


def main():
    # Configuração do parser de argumentos da linha de comando
    parser = argparse.ArgumentParser(
        description="Password Cracker — ferramenta educacional de quebra de hashes",
        epilog='Exemplo: python main.py --hash "900150983cd24fb0d6963f7d28e17f72" --type md5 --brute --threads 4',
    )
    parser.add_argument("--hash", required=True, help="Hash alvo a ser quebrado")
    parser.add_argument("--type", choices=TIPOS_VALIDOS, metavar="TIPO",
                        help=f"Tipo do hash ({' / '.join(TIPOS_VALIDOS)}). Se omitido, é detectado pelo comprimento")
    parser.add_argument("--wordlist", help="Caminho para o arquivo de wordlist (ataque de dicionário)")
    parser.add_argument("--brute", action="store_true", help="Ativa o ataque de força bruta")
    parser.add_argument("--threads", type=int, default=4, help="Número de threads (padrão: 4)")
    # Opções extras do brute force
    parser.add_argument("--min-length", type=int, default=1, help="Tamanho mínimo da senha no brute force (padrão: 1)")
    parser.add_argument("--max-length", type=int, default=4, help="Tamanho máximo da senha no brute force (padrão: 4)")
    parser.add_argument("--charset", help="Conjunto de caracteres do brute force (padrão: letras + números + símbolos)")

    args = parser.parse_args()

    # Exibe o banner no início
    print_banner()

    # Valida a escolha do modo de ataque
    if not args.wordlist and not args.brute:
        parser.error("escolha um modo de ataque: --wordlist <arquivo> ou --brute")

    # Determina o tipo de hash (usa o informado ou detecta pelo comprimento)
    hash_type = args.type or HashDetector.detect_hash_type(args.hash)
    if hash_type not in TIPOS_VALIDOS:
        parser.error(f"tipo de hash desconhecido para o hash informado (comprimento {len(args.hash)})")

    # Vários algoritmos compartilham o mesmo comprimento (ex.: md5/ntlm/md5_md5).
    # Se o tipo foi detectado, avisa quais outros são possíveis.
    if not args.type:
        outros = [t for t in HashDetector.tipos_possiveis(args.hash) if t != hash_type]
        if outros:
            print(f"  Aviso: comprimento ambíguo — se falhar, tente --type {' ou --type '.join(outros)}\n")

    print("=" * 60)
    print("  PASSWORD CRACKER")
    print("=" * 60)
    print(f"  Hash alvo : {args.hash}")
    print(f"  Tipo      : {hash_type}")
    print(f"  Modo      : {'força bruta' if args.brute else 'wordlist'}")
    print(f"  Threads   : {args.threads}")
    print("=" * 60)

    # Monta o cracker adequado ao modo escolhido
    if args.brute:
        charset = args.charset if args.charset else BruteForceCracker.CHARSET_ALL
        cracker = BruteForceCracker(
            args.hash, hash_type,
            min_length=args.min_length,
            max_length=args.max_length,
            charset=charset,
            num_threads=args.threads,
        )
        total = calcular_total_brute(charset, args.min_length, args.max_length)
        cracker_info = f"BruteForceCracker ({args.threads} threads, len {args.min_length}-{args.max_length}, charset {len(charset)} chars)"
    else:
        cracker = WordlistCracker(args.hash, hash_type, args.wordlist, num_threads=args.threads)
        total = contar_linhas(args.wordlist)
        if total == 0:
            parser.error(f"wordlist não encontrada ou vazia: {args.wordlist}")
        cracker_info = f"WordlistCracker ({args.threads} threads, {total} palavras)"

    # Executa o crack mostrando a barra de progresso
    print("\nIniciando... (Ctrl+C para cancelar)\n")
    inicio = time.time()
    try:
        senha, tentativas, tempo = executar_com_progresso(cracker, total)
    except KeyboardInterrupt:
        print("\n\nCancelado pelo usuário.")
        sys.exit(1)

    # Resultado final no terminal
    print("\n" + "=" * 60)
    if senha:
        print(f"  [OK] SENHA ENCONTRADA: {senha}")
    else:
        print("  [X] Senha nao encontrada.")
    print(f"  Tentativas : {tentativas}")
    print(f"  Tempo      : {tempo:.2f} segundos")
    print("=" * 60)

    # Gera os relatórios JSON e HTML
    reporter = Reporter()
    json_path = reporter.generate_json(args.hash, hash_type, senha, tentativas, tempo)
    html_path = reporter.generate_html(args.hash, hash_type, senha, tentativas, tempo, cracker_info=cracker_info)
    print(f"\n  Relatório JSON : {json_path}")
    print(f"  Relatório HTML : {html_path}")


if __name__ == "__main__":
    main()
