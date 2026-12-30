"""Baixo os zips da CVM e extraio só as demonstrações que uso."""
import io
import zipfile
from datetime import date
from pathlib import Path

import requests

URL = "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/{doc}/DADOS/{nome}.zip"
# uso o ITR, que é trimestral, e o DFP, que é anual
DOCUMENTOS = ("ITR", "DFP")
# pego resultado, ativo e passivo, sempre no consolidado
DEMONSTRACOES = ("DRE_con", "BPA_con", "BPP_con")
ANO_INICIAL = 2023


def extrair(conteudo, doc, ano, pasta):
    prefixo = f"{doc.lower()}_cia_aberta"
    with zipfile.ZipFile(io.BytesIO(conteudo)) as z:
        for demonstracao in DEMONSTRACOES:
            nome = f"{prefixo}_{demonstracao}_{ano}.csv"
            (pasta / nome).write_bytes(z.read(nome))


def baixar(pasta, ano_final=None):
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    for ano in range(ANO_INICIAL, (ano_final or date.today().year) + 1):
        for doc in DOCUMENTOS:
            nome = f"{doc.lower()}_cia_aberta_{ano}"
            resposta = requests.get(URL.format(doc=doc, nome=nome), timeout=180)
            # no começo do ano o arquivo do ano novo ainda não existe
            if resposta.status_code == 404 and ano == date.today().year:
                print(f"{nome}: ainda não publicado")
                continue
            resposta.raise_for_status()
            extrair(resposta.content, doc, ano, pasta)
            print(f"{nome}: {len(resposta.content) / 1e6:.0f} MB")
