# Arquitetura

## Objetivo
Aplicação Streamlit sem banco de dados para editar, finalizar, exportar e reimportar um checklist de implantação ERP.

## Componentes
- `app.py`: composição da aplicação e fluxo de sessão.
- `components/`: UI e estilos. Nenhuma regra de PDF fica aqui.
- `config/`: schema de campos, etapas, textos e identidade visual.
- `models/`: criação/estrutura do estado em memória.
- `modules/state_manager.py`: histórico, hash e operações de estado.
- `modules/pdf_generator.py`: PDF A4 landscape + estado JSON embutido.
- `modules/pdf_parser.py`: restauração determinística do estado.
- `modules/validators.py`: validação das duas frases e upload.
- `tests/`: testes de regressão e round-trip PDF -> estado.

## Persistência sem banco
O PDF é o artefato de continuidade. Cada exportação contém:
1. representação visual do checklist;
2. `checklist_state.json` como anexo interno do PDF;
3. cópia compactada do estado em metadado customizado como fallback.

A importação tenta primeiro o anexo e depois o metadado. Isso evita OCR e parsing posicional frágil.

## Imutabilidade histórica
Entradas anteriores não são exibidas em widgets editáveis. Uma nova finalização sempre faz append de um novo registro. Cada registro contém checksum SHA-256 para detecção de corrupção acidental.

Limite técnico: sem persistência externa ou assinatura com segredo do servidor, a imutabilidade é garantida pela aplicação, não contra adulteração manual deliberada do arquivo PDF fora do sistema.

## Evolução do schema
`schema_version` faz parte do estado. Para futuras versões, o parser deve introduzir funções de migração antes de popular a interface.
