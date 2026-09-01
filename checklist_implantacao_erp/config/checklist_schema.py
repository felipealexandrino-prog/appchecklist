"""Fonte única do conteúdo oficial do Checklist Inteligente de Implantação ERP.

IMPORTANTE: os textos abaixo correspondem ao conteúdo integral informado pela
Objetivo Sistemas. O app e o PDF consomem este schema diretamente para evitar
resumos, divergências ou duplicação de conteúdo em arquivos diferentes.
"""

APP_NAME = "Checklist Inteligente de Implantação ERP"
COMPANY_NAME = "Objetivo Sistemas"
SCHEMA_VERSION = "3.1"

BRAND = {
    "navy": "#191D3A",
    "orange": "#EA551D",
    "white": "#FFFFFF",
    "text": "#25283D",
    "muted": "#667085",
    "border": "#D9DDE7",
    "surface": "#F8F9FC",
    "success": "#17834A",
    "status_waiting": "#F4C542",
    "status_ok": "#17834A",
    "status_dispensed": "#2457B8",
    "warning": "#A15C00",
    "danger": "#B42318",
}

HEADER_TITLE = "CABEÇALHO OPERACIONAL"
HEADER_FIELDS = [
    {"id": "empresa_cliente", "label": "Empresa / Cliente", "kind": "text"},
    {"id": "responsavel", "label": "Responsável", "kind": "text"},
    {"id": "whatsapp", "label": "WhatsApp", "kind": "text"},
    {"id": "tecnico_responsavel", "label": "Técnico Responsável", "kind": "text"},
    {"id": "data_inicio", "label": "Data de Início", "kind": "date_text", "placeholder": "DD/MM/AAAA"},
    {"id": "data_entrega", "label": "Data de Entrega", "kind": "date_text", "placeholder": "DD/MM/AAAA"},
    {
        "id": "observacoes_particularidades",
        "label": "Observações / Particularidades do Cliente",
        "kind": "textarea",
        "lines": 2,
    },
]

STAGE_FOOTER_LABEL = "RODAPÉ DO CARD:"
STAGE_FOOTER_FIELDS = [
    {"id": "inicio", "label": "Início", "placeholder": "DD/MM/AAAA"},
    {"id": "conclusao", "label": "Conclusão", "placeholder": "DD/MM/AAAA"},
    {"id": "assinatura", "label": "Assinatura", "placeholder": ""},
]


def check(id_: str, label: str) -> dict:
    return {"type": "check", "id": id_, "label": label}


def inline_checks(*items: tuple[str, str]) -> dict:
    return {
        "type": "inline_checks",
        "items": [{"id": item_id, "label": label} for item_id, label in items],
    }


def field(id_: str, label: str) -> dict:
    return {"type": "field", "id": id_, "label": label}


def check_field(id_: str, label: str) -> dict:
    """Item com status de checklist e campo de texto associado na mesma linha."""
    return {"type": "check_field", "id": id_, "label": label}


def note(text: str) -> dict:
    return {"type": "note", "text": text}


STAGES = [
    {
        "id": "etapa_01",
        "title": "01. ADMISSÃO / FICHA CADASTRAL",
        "objective": "Confirmar dados cadastrais, estrutura e infraestrutura do cliente antes de iniciar a implantação.",
        "sections": [
            {
                "title": "DADOS DA EMPRESA:",
                "rows": [
                    check("razao_social_cnpj_confirmados", "Razão social e CNPJ confirmados"),
                    check("segmento_definido", "Segmento definido"),
                    check("responsavel_implantacao_identificado", "Responsável pela implantação identificado"),
                ],
            },
            {
                "title": "ESTRUTURA OPERACIONAL:",
                "rows": [
                    check("numero_lojas_depositos_confirmado", "Nº de lojas/depósitos confirmado"),
                    check("sistema_anterior_identificado", "Sistema anterior identificado, se houver"),
                    check(
                        "numero_lojas_usuarios_limite_contratado",
                        "Nº de lojas/usuários conferido com o limite contratado",
                    ),
                ],
            },
            {
                "title": "SERVIÇOS CONTRATADOS:",
                "rows": [
                    inline_checks(("pix", "PIX"), ("tef", "TEF"), ("boleto", "Boleto")),
                    inline_checks(
                        ("loja_virtual", "Loja Virtual"),
                        ("conciliacao_bancaria", "Concil. bancária"),
                        ("conciliacao_cartoes", "Concil. cartões"),
                    ),
                    check_field("integracoes", "Integrações"),
                ],
            },
            {
                "title": "INFRAESTRUTURA DO CLIENTE — TESTADA:",
                "rows": [
                    inline_checks(
                        ("notebook_pc", "Notebook/PC"),
                        ("impressora_termica", "Impressora térmica"),
                        ("impressora_etiqueta", "Impressora etiqueta"),
                    ),
                    inline_checks(
                        ("leitor_barras", "Leitor de barras"),
                        ("internet", "Internet"),
                        ("maquineta", "Maquineta"),
                    ),
                ],
            },
        ],
    },
    {
        "id": "etapa_02",
        "title": "02. CADASTROS BASE DO SISTEMA",
        "objective": "Estruturar o ambiente inicial do sistema.",
        "sections": [
            {
                "title": "CADASTRO DA EMPRESA:",
                "rows": [
                    check("cnpj_ativo_conferido", "CNPJ ativo conferido no cadastro"),
                    check("certificado_testado", "Certificado testado (assinatura de teste)"),
                    check("logomarca_conferida", "Logomarca conferida na tela/impressão"),
                ],
            },
            {
                "title": "USUÁRIOS E OPERAÇÃO:",
                "rows": [
                    check("login_usuario_cadastrado", "Login testado com usuário cadastrado"),
                    check("permissoes_perfil", "Permissões testadas em cada perfil criado"),
                    check("login_cada_colaborador", "Login testado com cada colaborador"),
                    check("comissao_venda_teste", "Comissão testada em venda de teste, se aplicável"),
                ],
            },
            {
                "title": "LOGÍSTICA:",
                "rows": [
                    check("transportadora_pedido_teste", "Transportadora testada em pedido de teste"),
                    check("local_retirada_venda", "Local de retirada testado — aparece correto na venda"),
                    check("expedicao_multilojas", "Expedição de outras unidades testada, se multilojas"),
                ],
            },
        ],
    },
    {
        "id": "etapa_03",
        "title": "03. MÓDULO DE SERVIÇOS",
        "objective": "Definir se o cliente vai trabalhar com prestação de serviços além da venda de produtos.",
        "sections": [
            {
                "title": "CLIENTE VAI TRABALHAR COM MÓDULO DE SERVIÇOS:",
                "rows": [inline_checks(("modulo_servicos_sim", "Sim"), ("modulo_servicos_nao", "Não"))],
            },
            {
                "title": "SE SIM:",
                "rows": [
                    check("cnae_servico_levantado", "CNAE de serviço levantado com o cliente"),
                    check("lista_servicos_levantada", "Lista completa de serviços prestados levantada"),
                    check("servico_teste_venda", "Serviço de teste cadastrado e lançado em venda"),
                    check("categoria_filtro_pdv", "Categoria testada por filtro no PDV"),
                    check("valor_servico_venda", "Valor do serviço conferido na venda de teste"),
                ],
            },
            {
                "title": "SE NÃO:",
                "rows": [check("modulo_servicos_nao_habilitado", "Módulo de serviços não habilitado")],
            },
            {
                "title": "",
                "rows": [
                    note(
                        "NOTA: Confirmar com o cliente antes de decidir: negócios que combinam produto + serviço (ex: salão, estofados, assistência técnica) geralmente precisam do módulo ativo desde o início."
                    )
                ],
            },
        ],
    },
    {
        "id": "etapa_04",
        "title": "04. PRODUTOS / IMPORTAÇÃO DE DADOS",
        "objective": "Estruturar o cadastro de produtos e validar necessidade de importação.",
        "prelude": [field("responsavel_tratativa", "Responsável pela tratativa")],
        "sections": [
            {
                "title": "TIPO DE CADASTRO:",
                "rows": [inline_checks(("cadastro_manual", "Manual"), ("cadastro_importacao", "Importação"))],
            },
            {
                "title": "SE IMPORTAÇÃO, CLIENTE DESEJA IMPORTAR:",
                "rows": [
                    check("importar_produtos", "Produtos"),
                    check("importar_clientes", "Clientes"),
                    check("importar_historico_vendas", "Histórico de vendas"),
                ],
            },
            {
                "title": "VALIDAÇÃO — AÇÃO OBRIGATÓRIA:",
                "rows": [
                    check(
                        "produto_teste_padrao_existente",
                        "Produto teste cadastrado — sequência numérica e dados conferidos com o padrão existente",
                    ),
                    check("estoque_fisico_amostragem", "Estoque físico conferido com o sistema, por amostragem"),
                    check("tabela_precos_venda_teste", "Tabela de preços testada em venda de teste"),
                ],
            },
        ],
    },
    {
        "id": "etapa_05",
        "title": "05. CONFIGURAÇÕES FINANCEIRAS",
        "objective": "Validar meios de pagamento e organizar o financeiro do cliente.",
        "sections": [
            {
                "title": "MEIOS DE PAGAMENTO — TESTADOS:",
                "rows": [
                    check("venda_cada_autorizadora", "Venda de teste lançada com cada autorizadora"),
                    check("taxa_cartao_fechamento", "Taxa de cartão conferida no fechamento da venda"),
                    check("qrcode_pix_leitura", "QR Code PIX gerado e leitura confirmada"),
                ],
            },
            {
                "title": "COBRANÇA E CAIXA — TESTADOS:",
                "rows": [
                    check("venda_cada_forma_pagamento", "Venda de teste lançada com cada forma de pagamento"),
                    check("boleto_teste", "Boleto de teste emitido e dados conferidos"),
                    check("venda_parcelada_maximo", "Venda parcelada testada no máximo definido"),
                    check("caixa_aberto_fechado", "Caixa aberto e fechado de teste, relatório conferido"),
                ],
            },
            {
                "title": "OPERAÇÃO — TESTADA:",
                "rows": [
                    inline_checks(("frete_venda", "Frete testado em venda"), ("montagem_venda", "Montagem testada em venda")),
                    inline_checks(
                        ("desconto_aceite_bloqueio", "Desconto testado (aceite/bloqueio)"),
                        ("comprovante_impresso", "Comprovante impresso e conferido"),
                    ),
                ],
            },
        ],
    },
    {
        "id": "etapa_06",
        "title": "06. CONFIGURAÇÃO FISCAL",
        "objective": "Garantir que a emissão fiscal esteja corretamente configurada e validada.",
        "sections": [
            {
                "title": "CLIENTE EMITE NOTA FISCAL:",
                "rows": [inline_checks(("emite_nota_sim", "Sim"), ("emite_nota_nao", "Não"))],
            },
            {
                "title": "SE SIM — EMISSÃO OBRIGATÓRIA DE TESTE:",
                "rows": [
                    check("nfe_teste_autorizada", "NF-e de teste emitida e autorização confirmada"),
                    check("nfce_teste_autorizada", "NFC-e de teste emitida e autorização confirmada"),
                    check("numeracao_ultima_nota", "Numeração conferida com a última nota informada"),
                    check("cupom_fiscal_csc", "Cupom fiscal de teste emitido, se usa CSC"),
                ],
            },
            {
                "title": "COMPLEMENTAR — TESTADO:",
                "rows": [
                    check("natureza_operacao_lancamento", "Natureza de operação testada em lançamento"),
                    check("lancamento_plano_contas", "Lançamento conferido no plano de contas"),
                    check("entrada_nota_fornecedor", "Entrada de nota de fornecedor testada"),
                ],
            },
            {
                "title": "",
                "rows": [
                    note(
                        "NOTA: Se o cliente ainda não emite nota, alinhar o fluxo com o contador antes de configurar o ambiente fiscal."
                    )
                ],
            },
        ],
    },
    {
        "id": "etapa_07",
        "title": "07. TREINAMENTO DA EQUIPE",
        "objective": "Garantir que o cliente saiba operar o sistema no dia a dia.",
        "sections": [
            {
                "title": "CLIENTE EXECUTOU SOZINHO, SEM APOIO:",
                "rows": [
                    check("cadastrou_produto_servico", "Cadastrou um produto/serviço"),
                    check("lancou_venda_pdv", "Lançou uma venda completa no PDV"),
                    check("emitiu_nota_fiscal", "Emitiu uma nota fiscal"),
                    check("consultou_estoque_relatorios", "Consultou estoque e relatórios"),
                    check("abertura_fechamento_caixa", "Realizou rotina de abertura/fechamento de caixa"),
                ],
            },
            {
                "title": "",
                "rows": [
                    note(
                        "NOTA: Não marcar apenas por ter mostrado — o cliente precisa repetir cada ação sozinho antes da entrega final."
                    )
                ],
            },
        ],
    },
    {
        "id": "etapa_08",
        "title": "08. TESTES / VALIDAÇÃO",
        "objective": "Validar o funcionamento do sistema antes da entrada em produção.",
        "sections": [
            {
                "title": "CHECKLIST:",
                "rows": [
                    check("venda_teste_finalizada", "Venda de teste lançada e finalizada"),
                    check("nfe_nfce_conferidas", "NF-e e NFC-e de teste emitidas e conferidas"),
                    check("comprovante_termica_etiqueta", "Comprovante térmica/etiqueta impresso e conferido"),
                    check("contagem_estoque_validada", "Contagem de estoque testada e validada"),
                    check("relatorio_gerencial", "Relatório gerencial de teste gerado e conferido"),
                ],
            },
            {
                "title": "OBSERVAÇÕES DO CLIENTE:",
                "rows": [
                    check("observacoes_especificas_validadas", "Observações específicas atendidas e validadas")
                ],
            },
        ],
    },
    {
        "id": "etapa_09",
        "title": "09. INAUGURAÇÃO / ENTREGA FINAL",
        "objective": "Confirmar a entrada em produção e encerrar a implantação.",
        "sections": [
            {
                "title": "CHECKLIST:",
                "rows": [
                    check("sistema_producao", "Sistema liberado para uso em produção"),
                    check("cliente_confirmou_funcionamento", "Cliente confirmou funcionamento"),
                    check("avaliacao_geral_responsavel", "Avaliação geral feita pelo responsável"),
                    check("duvidas_esclarecidas", "Dúvidas do cliente esclarecidas"),
                    check("processo_encerrado", "Processo de implantação encerrado"),
                ],
            }
        ],
    },
]

CONFIRMATION_TITLE = "CONFIRMAÇÃO GERAL DA IMPLANTAÇÃO"
CONFIRMATION_FIELDS = [
    {"id": "responsavel_principal", "label": "Responsável Principal"},
    {"id": "assinatura_responsavel_principal", "label": "Assinatura"},
    {"id": "gestor_responsavel", "label": "Gestor Responsável"},
    {"id": "assinatura_gestor_responsavel", "label": "Assinatura"},
    {"id": "data_confirmacao_final", "label": "Data da Confirmação Final", "placeholder": "DD/MM/AAAA"},
]

PAGE_TWO_TITLE = "PÁGINA 2 — OBSERVAÇÕES POR ETAPA"
HISTORY_TITLE = "Atualizações Diárias / Histórico"
