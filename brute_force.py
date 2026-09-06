import threading
from queue import Queue, Full
from threading import Lock
import time
import string
import itertools
from hasher import HashDetector

class BruteForceCracker:
    # Charsets pré-definidos
    CHARSET_DIGITS = string.digits
    CHARSET_LOWER = string.ascii_lowercase
    CHARSET_UPPER = string.ascii_uppercase
    CHARSET_LETTERS = string.ascii_letters
    CHARSET_SYMBOLS = string.punctuation
    CHARSET_ALL = string.ascii_letters + string.digits + string.punctuation

    def __init__(self, target_hash, hash_type, min_length=1, max_length=4,
                 charset=None, num_threads=4):
        self.target_hash = target_hash.lower()
        self.hash_type = hash_type
        self.min_length = min_length
        self.max_length = max_length
        self.charset = charset if charset else self.CHARSET_ALL
        self.num_threads = num_threads
        self.found = False
        self.result = None
        self.lock = Lock()  # Protege acesso a variáveis compartilhadas
        self.attempts = 0

    def hash_password(self, password):
        """Usa a função do HashDetector"""
        return HashDetector.hash_password(password, self.hash_type)

    def worker(self, candidate_queue):
        """Thread worker — processa candidatos da fila"""
        while True:
            candidate = candidate_queue.get()

            if candidate is None:  # Sinal de parada
                break

            # Para se outra thread já encontrou a senha
            if self.found:
                break

            candidate_hash = self.hash_password(candidate)

            with self.lock:
                self.attempts += 1

            # Compara com o hash alvo
            if candidate_hash == self.target_hash:
                with self.lock:
                    self.found = True
                    self.result = candidate
                break

    def _generate_candidates(self):
        """Gera todas as combinações de caracteres dentro dos limites"""
        for length in range(self.min_length, self.max_length + 1):
            for combo in itertools.product(self.charset, repeat=length):
                yield ''.join(combo)

    def crack(self):
        """Inicia o brute force multi-thread"""
        start_time = time.time()
        candidate_queue = Queue(maxsize=self.num_threads * 1000)

        # Cria e inicia as threads
        threads = []
        for _ in range(self.num_threads):
            t = threading.Thread(target=self.worker, args=(candidate_queue,))
            t.daemon = True
            t.start()
            threads.append(t)

        # Alimenta a fila com os candidatos gerados
        for candidate in self._generate_candidates():
            if self.found:
                break
            # put com timeout para não travar caso as threads já tenham parado
            while not self.found:
                try:
                    candidate_queue.put(candidate, timeout=0.5)
                    break
                except Full:
                    continue

        # Sinaliza fim da fila (uma parada por thread)
        for _ in range(self.num_threads):
            try:
                candidate_queue.put(None, timeout=0.5)
            except Full:
                pass

        # Espera todas as threads terminarem
        for t in threads:
            t.join()

        elapsed_time = time.time() - start_time
        return self.result, self.attempts, elapsed_time


if __name__ == "__main__":
    senha_teste = "abc"
    tipo = "md5"
    alvo = HashDetector.hash_password(senha_teste, tipo)

    cracker = BruteForceCracker(alvo, tipo, min_length=1, max_length=4,
                                charset=BruteForceCracker.CHARSET_LOWER,
                                num_threads=4)
    resultado, tentativas, tempo = cracker.crack()

    print(f"Senha encontrada: {resultado}")
    print(f"Tentativas: {tentativas}")
    print(f"Tempo decorrido: {tempo:.2f}s")
