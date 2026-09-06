import os
import json
from datetime import datetime

class Reporter:
    """Gera relatórios dos resultados do cracker em JSON e HTML"""

    def __init__(self, results_dir="results"):
        self.results_dir = results_dir
        # Cria a pasta de resultados se ainda não existir
        os.makedirs(self.results_dir, exist_ok=True)

    def _timestamp(self):
        """Retorna o timestamp atual formatado: 2026-06-29_15-30-45"""
        return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    def _build_data(self, target_hash, hash_type, password, attempts, elapsed_time):
        """Monta o dicionário padrão com os dados do resultado"""
        return {
            "hash": target_hash,
            "tipo": hash_type,
            "senha_encontrada": password,
            "tentativas": attempts,
            "tempo": round(elapsed_time, 4),
            "status": "SUCESSO" if password else "FALHA",
        }

    def generate_json(self, target_hash, hash_type, password, attempts, elapsed_time):
        """Gera o relatório em formato JSON e salva em results/"""
        data = self._build_data(target_hash, hash_type, password, attempts, elapsed_time)
        data["timestamp"] = self._timestamp()

        filename = f"resultado_{data['timestamp']}.json"
        filepath = os.path.join(self.results_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        return filepath

    def generate_html(self, target_hash, hash_type, password, attempts, elapsed_time,
                      cracker_info="BruteForceCracker"):
        """Gera o relatório em formato HTML (tabela estilizada) e salva em results/"""
        data = self._build_data(target_hash, hash_type, password, attempts, elapsed_time)
        timestamp = self._timestamp()
        data_legivel = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        # Cor do status: verde para sucesso, vermelho para falha
        status_cor = "#2ecc71" if password else "#e74c3c"
        senha_exibida = password if password else "— não encontrada —"

        html = f"""<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <title>Relatório do Password Cracker</title>
    <style>
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background: #1e1e2e;
            color: #e0e0e0;
            margin: 0;
            padding: 40px;
        }}
        .card {{
            max-width: 700px;
            margin: 0 auto;
            background: #2a2a3d;
            border-radius: 12px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
            overflow: hidden;
        }}
        h1 {{
            background: #3b3b52;
            margin: 0;
            padding: 20px 30px;
            font-size: 20px;
            color: #fff;
        }}
        .meta {{
            padding: 10px 30px;
            font-size: 13px;
            color: #a0a0b0;
            border-bottom: 1px solid #3b3b52;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th, td {{
            text-align: left;
            padding: 14px 30px;
            border-bottom: 1px solid #3b3b52;
            font-size: 14px;
        }}
        th {{
            width: 35%;
            color: #9b9bb5;
            font-weight: 600;
        }}
        td.hash {{
            font-family: 'Consolas', monospace;
            word-break: break-all;
            color: #f0c674;
        }}
        .status {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 6px;
            font-weight: bold;
            color: #fff;
            background: {status_cor};
        }}
        .senha {{
            font-family: 'Consolas', monospace;
            font-size: 16px;
            color: #2ecc71;
        }}
        footer {{
            padding: 16px 30px;
            font-size: 12px;
            color: #70708a;
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="card">
        <h1>Relatório do Password Cracker</h1>
        <div class="meta">
            Gerado em: {data_legivel} &nbsp;|&nbsp; Cracker: {cracker_info}
        </div>
        <table>
            <tr><th>Hash alvo</th><td class="hash">{data['hash']}</td></tr>
            <tr><th>Tipo de hash</th><td>{data['tipo']}</td></tr>
            <tr><th>Status</th><td><span class="status">{data['status']}</span></td></tr>
            <tr><th>Senha encontrada</th><td class="senha">{senha_exibida}</td></tr>
            <tr><th>Tentativas</th><td>{data['tentativas']}</td></tr>
            <tr><th>Tempo decorrido</th><td>{data['tempo']} segundos</td></tr>
        </table>
        <footer>Password Cracker &mdash; ferramenta educacional</footer>
    </div>
</body>
</html>
"""

        filename = f"resultado_{timestamp}.html"
        filepath = os.path.join(self.results_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)

        return filepath


if __name__ == "__main__":
    # Exemplo de uso com dados fictícios
    reporter = Reporter()
    json_path = reporter.generate_json(
        target_hash="900150983cd24fb0d6963f7d28e17f72",
        hash_type="md5",
        password="abc",
        attempts=731,
        elapsed_time=0.0123,
    )
    html_path = reporter.generate_html(
        target_hash="900150983cd24fb0d6963f7d28e17f72",
        hash_type="md5",
        password="abc",
        attempts=731,
        elapsed_time=0.0123,
        cracker_info="BruteForceCracker (4 threads, charset=lower)",
    )
    print(f"JSON salvo em: {json_path}")
    print(f"HTML salvo em: {html_path}")
