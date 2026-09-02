# Checklist Inteligente de Implantação ERP — Objetivo Sistemas

 DESENVOLVIDO POR FELIPE ALEXANDRINO
Web app em **Python + Streamlit**, sem banco de dados, para editar o checklist oficial de implantação, gerar PDF A4 Landscape e continuar a edição posteriormente importando o próprio PDF.

A versão atual contém **na íntegra** o conteúdo operacional informado pela Objetivo Sistemas: 9 etapas, subgrupos, objetivos, notas, campos específicos, rodapé individual de cada card, confirmação geral e 9 áreas de observações. Nenhum item do checklist é resumido no PDF.

## 1. Arquitetura

```text
checklist_implantacao_erp/
├── app.py
├── requirements.txt
├── requirements-dev.txt
├── .streamlit/
│   └── config.toml
├── components/
│   ├── __init__.py
│   ├── styles.py
│   └── ui.py
├── config/
│   ├── __init__.py
│   └── checklist_schema.py
├── models/
│   ├── __init__.py
│   └── checklist_state.py
├── modules/
│   ├── __init__.py
│   ├── checklist_items.py
│   ├── pdf_generator.py
│   ├── pdf_parser.py
│   ├── state_manager.py
│   └── validators.py
├── tests/
│   ├── test_history.py
│   ├── test_pdf_layout.py
│   ├── test_roundtrip.py
│   ├── test_schema_content.py
│   └── test_validation.py
└── docs/
    ├── architecture.md
    └── quality.md
```

## 2. Conteúdo integral do checklist

`config/checklist_schema.py` é a fonte única dos textos oficiais. Ele contém:

- Cabeçalho operacional com Empresa / Cliente, Responsável, WhatsApp, Técnico Responsável, datas e particularidades;
- 9 etapas completas com objetivos e todos os subgrupos;
- **81 itens de status** operacionais (incluindo o check associado ao campo Integrações);
- campos específicos como Integrações e Responsável pela tratativa;
- Início, Conclusão e Assinatura no rodapé de cada uma das 9 etapas;
- Confirmação Geral da Implantação;
- 9 observações independentes da Página 2.

O gerador de PDF consome diretamente esse mesmo schema. Assim, a interface e o documento impresso não mantêm versões separadas dos textos.

## 3. Interface Light / Dark / System

O CSS não força fundo branco nem texto preto na página. A interface utiliza as variáveis do tema ativo do Streamlit:

- `var(--background-color)`
- `var(--secondary-background-color)`
- `var(--text-color)`
- `var(--primary-color)`

Inputs, textareas, controles de status, cards, tabs, títulos e histórico acompanham Light/Dark/System. Os campos permanecem nativos do Streamlit: clicou, já pode digitar; os controles de status respondem com um clique e não existe `st.form` intermediário.

## 4. Estrutura visual

### Página 1

1. Cabeçalho Operacional;
2. grid 3 × 3 com as 9 etapas completas;
3. rodapé de cada card com Início, Conclusão e Assinatura;
4. Confirmação Geral da Implantação.

### Página 2

1. 9 cards de observações, um para cada etapa;
2. observações dos itens exibidas automaticamente no formato `E##-## - Tópico` + observação/evidência;
3. campo de registro manual adicional em cada etapa;
4. seção **Pendências da Implantação**, logo abaixo das observações na interface e em página própria imediatamente após as observações no PDF quando houver itens ativos;
5. seção **Atualizações Diárias / Histórico**.

O PDF é gerado em **A4 Landscape**. As duas páginas do checklist continuam sendo as páginas principais. Pendências e continuações são adicionadas somente quando necessárias, sem descartar, resumir ou cortar informação.

## 5. Regra obrigatória de finalização diária

O PDF para download é liberado quando a atualização obrigatória do dia estiver preenchida; “Próximos tópicos a serem discutidos” é opcional.

Ao finalizar:

1. a atualização do dia e, quando informado, os próximos tópicos são anexados ao histórico;
2. o PDF é regenerado;
3. as frases aparecem em tamanho reduzido em `Atualizações Diárias / Histórico`;
4. o download é liberado;
5. qualquer edição posterior invalida o PDF anterior, exigindo nova finalização.

Ao reimportar o PDF, entradas anteriores do histórico não são expostas em campos editáveis. Checkups, cabeçalho, campos das etapas, rodapés e observações continuam editáveis.

## 6. Persistência sem banco de dados

O estado vive em `st.session_state` durante a sessão. Cada PDF exportado contém:

1. a representação visual imprimível;
2. `checklist_state.json` embutido como anexo interno;
3. uma cópia compactada do estado em metadado customizado como fallback.

Na importação, o app recupera o JSON embutido. Não há OCR nem tentativa de adivinhar checkboxes por coordenadas.

A versão atual também possui migração defensiva para PDFs gerados pela versão anterior do projeto: histórico e observações são preservados; checkups antigos só são transportados quando existe correspondência textual segura.

## 7. Executar localmente

Recomendado: Python 3.12+.

### Windows PowerShell

```powershell
cd checklist_implantacao_erp
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

### Linux/macOS

```bash
cd checklist_implantacao_erp
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## 8. Testes

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

A suíte valida:

- obrigatoriedade apenas da atualização do dia;
- histórico por append e checksums;
- round-trip `estado → PDF → estado`;
- A4 Landscape e estrutura das páginas;
- presença do conteúdo oficial no schema;
- presença dos textos oficiais no PDF renderizado/extrável;
- total de 9 etapas e 81 itens de status, incluindo 19 itens na Etapa 01.

## 9. Deploy no Streamlit Community Cloud

1. Crie um repositório no GitHub.
2. Envie esta pasta para o repositório.
3. Confirme `requirements.txt` e `.streamlit/config.toml` versionados.
4. No Streamlit Community Cloud, escolha **Create app**.
5. Selecione o repositório e use `app.py` como entrypoint.
6. Faça o deploy.

Não é necessário banco, volume persistente ou serviço externo.

## 10. Observação de segurança e imutabilidade

O histórico é imutável **pela aplicação**: registros anteriores não recebem widgets de edição e cada registro possui checksum SHA-256 para detecção de alteração acidental. Como o projeto deliberadamente não possui banco nem segredo persistente no servidor, não é possível garantir imutabilidade criptográfica contra alguém que deliberadamente edite o arquivo PDF/JSON fora do sistema.

## Versão 7 - observações vinculadas e pendências estritas

A Página 2 passou a consolidar automaticamente todas as **Observações / Evidências** cadastradas pelo botão 📝 do checklist dentro do card da etapa correspondente. Cada registro usa um ID estável no padrão `E##-##`, seguido do tópico em negrito/azul e da observação logo abaixo. O registro manual geral por etapa permanece disponível.

A seção **Pendências da Implantação** foi movida para baixo dos cards de observações na interface. No PDF ela é gerada em página corporativa própria imediatamente após as páginas de observações/continuação. A tabela usa `ID, ETAPA, TÓPICO, RESPONSÁVEL, STATUS, OBSERVAÇÃO / EVIDÊNCIA`, contador `X pendência(s) encontrada(s)` e o critério visual solicitado.

O filtro agora é estrito: entra automaticamente quem estiver em **Aguardando cliente**; uma observação só vira pendência adicional quando estiver explicitamente marcada como ativa e o item ainda não estiver em **Ok** ou **Dispensado**. Observações de itens já resolvidos continuam aparecendo nos cards de observações, mas não contaminam a tabela de pendências.

Os IDs são derivados da posição oficial do item em cada etapa, por exemplo `E02-05 - Permissões testadas em cada perfil criado`, garantindo consistência entre tela e PDF.

## Versão 5 - correção de tema e conclusão visual por etapa

A V5 corrige o erro de execução do CSS no Streamlit Cloud removendo CSS de dentro de `f-string`. As cores corporativas são injetadas por placeholders, evitando que chaves CSS sejam interpretadas como expressões Python.

Cada card agora exibe um contador `resolvidos/total`. Apenas estados **Ok** e **Disp.** incrementam o contador; **Vazio** e **A.C** não contam. Quando a etapa chega a 100%, o card recebe borda e sombra verde na interface e borda verde com contador destacado no PDF. A Etapa 01 passa a ter **19/19** porque o item **Integrações** possui tanto status quanto campo de texto, conforme o checklist original.

A compatibilidade com PDFs V4 (schema 3.0) foi preservada: o texto antigo de Integrações continua carregado e apenas o novo status desse item inicia vazio.

## Versão 4 - estados inteligentes, observações por item e pendências

Cada item do checklist deixou de ser booleano e possui quatro estados persistidos: `vazio`, `aguardando_cliente`, `ok` e `dispensado`. Na interface, um clique no controle de ciclo avança para o próximo estado. O indicador visual usa A.C (amarelo), Ok (verde) e Disp. (azul).

O botão 📝 de cada item abre edição rápida de **Observação / evidência**, **Responsável** e o marcador **Observação representa pendência ativa**. Esses dados são gravados no estado JSON interno do PDF e restaurados integralmente na reimportação.

A aba **Pendências** consolida automaticamente itens em `Aguardando cliente` e itens cuja observação esteja marcada como pendência ativa. A tabela contém ID, Etapa, Pendência, Responsável, Status e Observação / Evidência.

Na etapa 03, a pergunta **Cliente vai trabalhar com módulo de serviços?** é um controle Sim/Não dedicado. Ao selecionar **Não**, todos os itens operacionais internos do módulo são automaticamente atualizados para `Dispensado`; a resposta Não permanece registrada no item original correspondente.

O PDF mantém as duas páginas-base do checklist em A4 Landscape. Quando existem pendências e/ou observações por item, páginas suplementares corporativas são adicionadas sem remover ou resumir nenhum conteúdo original. O estado estruturado completo continua embutido como `checklist_state.json`, com fallback de metadados; `pypdf` é usado para o estado e `pdfplumber` fica disponível para inspeção textual/fallback de PDFs sem estado estruturado.

### Observações por etapa (somente leitura)

A Página 2 não possui campos de edição próprios. Cada card é preenchido automaticamente apenas pelas observações/evidências registradas no botão **+ Obs** dos itens da Página 1. O mesmo coletor de dados é usado pela interface Streamlit e pelo gerador ReportLab, evitando divergência entre tela e PDF. Campos gerais de observação de versões anteriores permanecem no estado interno apenas para compatibilidade de importação, mas não são exibidos nem impressos nessa grade.

