VERSION = "v0.5"

# Códigos de cor ANSI (funcionam na maioria dos terminais modernos)
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BOLD = "\033[1m"
RESET = "\033[0m"

# ASCII art de "PASSWORD CRACKER"
ASCII_ART = r"""
 ____   _    ____  ______        _____  ____  ____
|  _ \ / \  / ___||  _ \ \      / / _ \|  _ \|  _ \
| |_) / _ \ \___ \| |_) \ \ /\ / / | | | |_) | | | |
|  __/ ___ \ ___) |  __/ \ V  V /| |_| |  _ <| |_| |
|_| /_/   \_\____/|_|     \_/\_/  \___/|_| \_\____/

  ____ ____      _    ____ _  _______ ____
 / ___|  _ \    / \  / ___| |/ / ____|  _ \
| |   | |_) |  / _ \| |   | ' /|  _| | |_) |
| |___|  _ <  / ___ \ |___| . \| |___|  _ <
 \____|_| \_\/_/   \_\____|_|\_\_____|_| \_\
"""


def print_banner():
    """Exibe o banner do programa no início da execução"""
    print(f"{CYAN}{BOLD}{ASCII_ART}{RESET}")
    print(f"{GREEN}  Password Cracker {VERSION} - Hash Cracking Tool{RESET}")
    print(f"{YELLOW}  Author : Pedro Trindade (@PedroSinged){RESET}")
    print(f"{YELLOW}  GitHub : github.com/PedroSinged/password-cracker{RESET}")
    print()


if __name__ == "__main__":
    print_banner()
