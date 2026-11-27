"""Relatório de vendas e regra de desconto por faixa de faturamento."""
from models import pedido_model
from models.database import get_db

# (faturamento acima de, taxa de desconto), da maior faixa para a menor.
FAIXAS_DESCONTO = (
    (10000, 0.1),
    (5000, 0.05),
    (1000, 0.02),
)


def calcular_desconto(faturamento):
    for limite, taxa in FAIXAS_DESCONTO:
        if faturamento > limite:
            return faturamento * taxa
    return 0


def relatorio_vendas():
    estatisticas = pedido_model.estatisticas_vendas(get_db())
    total_pedidos = estatisticas["total_pedidos"]
    faturamento = estatisticas["faturamento"]
    desconto = calcular_desconto(faturamento)
    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": estatisticas["pendentes"],
        "pedidos_aprovados": estatisticas["aprovados"],
        "pedidos_cancelados": estatisticas["cancelados"],
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }
