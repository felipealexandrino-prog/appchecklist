"""Schema visual e funcional do checklist.

Edite apenas este arquivo para substituir os títulos/itens pelos textos exatos
presentes no checklist oficial da Objetivo Sistemas.
"""

APP_NAME = "Checklist Inteligente de Implantação ERP"
COMPANY_NAME = "Objetivo Sistemas"
SCHEMA_VERSION = "1.0"

BRAND = {
    "navy": "#191D3A",
    "orange": "#EA551D",
    "white": "#FFFFFF",
    "text": "#25283D",
    "muted": "#667085",
    "border": "#D9DDE7",
    "success": "#237A57",
    "warning": "#A15C00",
    "danger": "#B42318",
}

HEADER_FIELDS = [
    ("cliente", "Cliente / Empresa"),
    ("cnpj", "CNPJ / CPF"),
    ("implantador", "Implantador responsável"),
    ("responsavel_cliente", "Responsável no cliente"),
    ("data_inicio", "Data de início"),
    ("previsao_go_live", "Previsão de Go-Live"),
    ("unidades", "Unidade(s) / Filial(is)"),
    ("ambiente", "Ambiente / Observação operacional"),
]

# Conteúdo-base funcional. Troque os textos abaixo pelos itens exatos do PDF
# oficial sem precisar alterar app.py, parser ou gerador de PDF.
STAGES = [
    {
        "id": "etapa_1",
        "title": "1. Levantamento e Acessos",
        "items": [
            "Dados da empresa conferidos",
            "Acessos e responsáveis definidos",
            "Escopo da implantação alinhado",
            "Cronograma inicial validado",
        ],
    },
    {
        "id": "etapa_2",
        "title": "2. Cadastros Básicos",
        "items": [
            "Empresas e unidades cadastradas",
            "Usuários e permissões configurados",
            "Clientes e fornecedores revisados",
            "Parâmetros gerais conferidos",
        ],
    },
    {
        "id": "etapa_3",
        "title": "3. Produtos e Estoque",
        "items": [
            "Produtos importados/cadastrados",
            "Tributações básicas revisadas",
            "Saldos iniciais de estoque conferidos",
            "Grupos, marcas e unidades validados",
        ],
    },
    {
        "id": "etapa_4",
        "title": "4. Compras e Fornecedores",
        "items": [
            "Fluxo de compras configurado",
            "Entrada de mercadoria testada",
            "Fornecedores principais validados",
            "Regras de custo conferidas",
        ],
    },
    {
        "id": "etapa_5",
        "title": "5. Vendas e PDV",
        "items": [
            "PDV / frente de caixa configurado",
            "Formas de pagamento cadastradas",
            "Venda completa testada",
            "Impressoras e periféricos validados",
        ],
    },
    {
        "id": "etapa_6",
        "title": "6. Financeiro",
        "items": [
            "Contas e categorias configuradas",
            "Contas a pagar testadas",
            "Contas a receber testadas",
            "Caixa e conciliações validados",
        ],
    },
    {
        "id": "etapa_7",
        "title": "7. Fiscal e Documentos",
        "items": [
            "Certificado e dados fiscais validados",
            "NF-e / NFC-e configuradas",
            "CFOP, CST/CSOSN e regras revisados",
            "Emissão fiscal homologada",
        ],
    },
    {
        "id": "etapa_8",
        "title": "8. Integrações e Rotinas",
        "items": [
            "Integrações necessárias configuradas",
            "Backups/rotinas operacionais alinhados",
            "Relatórios principais validados",
            "Pendências técnicas registradas",
        ],
    },
    {
        "id": "etapa_9",
        "title": "9. Treinamento e Go-Live",
        "items": [
            "Usuários-chave treinados",
            "Operação assistida realizada",
            "Pendências críticas encerradas",
            "Go-Live / entrega confirmados",
        ],
    },
]
