import threading
from queue import Queue
from threading import Lock
import time
from hasher import HashDetector

class WordlistCracker:
    def __init__(self, target_hash, hash_type, wordlist_path, num_threads=4):
        self.target_hash = target_hash.lower()
        self.hash_type = hash_type
        self.wordlist_path = wordlist_path
        self.num_threads = num_threads
        self.found = False
        self.result = None
        self.lock = Lock()  # Protege acesso a variáveis compartilhadas
        self.attempts = 0
        
    def hash_password(self, password):
        """Usa a função do HashDetector"""
        return HashDetector.hash_password(password, self.hash_type)
    
    def worker(self, password_queue):
        """Thread worker — processa senhas da fila"""
        while True:
            password = password_queue.get()

            if password is None:  # Sinal de parada
                break

            # Para se outra thread já encontrou a senha
            if self.found:
                break

            # Tenta fazer hash da senha
            password_hash = self.hash_password(password.strip())

            with self.lock:
                self.attempts += 1

            # Compara com o hash alvo
            if password_hash == self.target_hash:
                with self.lock:
                    self.found = True
                    self.result = password.strip()
                break
    
    def crack(self):
        """Inicia o crack multi-thread"""
        start_time = time.time()
        password_queue = Queue()
        
        # Cria e inicia as threads
        threads = []
        for _ in range(self.num_threads):
            t = threading.Thread(target=self.worker, args=(password_queue,))
            t.daemon = True
            t.start()
            threads.append(t)
        
        # Carrega as senhas do wordlist na fila
        try:
            with open(self.wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    if self.found:
                        break
                    password_queue.put(line)
        except FileNotFoundError:
            return None, self.attempts, time.time() - start_time

        # Sinaliza fim da fila (uma parada por thread)
        for _ in range(self.num_threads):
            password_queue.put(None)

        # Espera todas as threads terminarem
        for t in threads:
            t.join()
        
        elapsed_time = time.time() - start_time
        return self.result, self.attempts, elapsed_time