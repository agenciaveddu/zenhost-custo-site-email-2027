"""Confere as duas séries públicas e recalcula o custo de site e e-mail."""
import argparse
import csv
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

BASE = Path(__file__).resolve().parent
CENTAVO = Decimal("0.01")


def ler(nome):
    with (BASE / nome).open(encoding="utf-8-sig", newline="") as fonte:
        return list(csv.DictReader(fonte, delimiter=";"))


def valor(s):
    if not re.fullmatch(r"\d{1,6}([,.]\d{1,2})?", s):
        raise ValueError("Informe reais sem separador de milhar e até duas casas decimais.")
    return Decimal(s.replace(",", "."))


def brl(v):
    return ("R$ %.2f" % v).replace(".", ",")


def validar(condicao, contexto):
    if not condicao:
        raise ValueError("Divergência nos dados de " + contexto)


def comparar(site):
    hospedagem = ler("dados.csv")
    email = ler("outlook.csv")
    validar(len(hospedagem) == 12 and len(email) == 10, "quantidade de linhas")
    for n in (5, 10):
        print(f"\n{n} caixas | Hospedagem com e-mail")
        h = [r for r in hospedagem if int(r["Caixas simuladas"]) == n]
        e = [r for r in email if int(r["caixas"]) == n]
        validar(len({r["Empresa"] for r in h}) == 6 and len({r["plano"] for r in e}) == 5, "planos")
        for r in h:
            ciclo = int(r["Meses iniciais"])
            total = valor(r["Ciclo inicial BRL"])
            uso = (total * 12 / ciclo).quantize(CENTAVO, rounding=ROUND_HALF_UP)
            validar(uso == valor(r["Uso BRL"]) and total == valor(r["Compromisso BRL"]), r["Empresa"])
            print(f'{r["Empresa"]}: {brl(total)} por {ciclo} meses, {brl(uso)} proporcionais a 12 meses')
        print(f"\n{n} caixas | Contratos anuais, site avulso de {brl(site)}")
        for r in e:
            pacote = r["base"] == "pacote anual"
            validar(pacote or r["base"] == "usuario por mes no anual", r["plano"])
            contrato = valor(r["preco_brl"]) * (1 if pacote else n * 12)
            extra = 0 if pacote else Decimal(240)
            validar(contrato == valor(r["contrato_12m_brl"]) and extra == valor(r["site_adicional_exemplo_brl"])
                    and contrato + extra == valor(r["total_12m_exemplo_brl"]), r["plano"])
            print(f'{r["plano"]}: {brl(contrato)} de contrato, {brl(contrato if pacote else contrato + site)} com site')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=valor, default="240", help="Custo anual da hospedagem à parte em reais")
    comparar(parser.parse_args().site)
