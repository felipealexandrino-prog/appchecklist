# Arquitetura

## Objetivo
Aplicação Streamlit sem banco de dados para editar, finalizar, exportar e reimportar o Checklist Inteligente de Implantação ERP da Objetivo Sistemas.

## Componentes
- `app.py`: composição da aplicação, sessão, importação e finalização.
- `components/`: UI, grid de cards, observações e CSS adaptativo Light/Dark.
- `config/checklist_schema.py`: fonte única do conteúdo integral das 9 etapas.
- `models/checklist_state.py`: geração do estado completo em memória.
- `modules/state_manager.py`: append do histórico, checksums e digest do estado.
- `modules/pdf_generator.py`: PDF A4 Landscape em duas páginas principais + continuações quando necessárias.
- `modules/pdf_parser.py`: restauração determinística e migração de versões anteriores.
- `modules/validators.py`: regras de upload e obrigatoriedade da atualização diária; próximos tópicos são opcionais.
- `tests/`: regressão de conteúdo, layout, histórico e round-trip.

## Persistência sem banco
Cada PDF contém a representação visual, um `checklist_state.json` anexado internamente e uma cópia compactada em metadados. A restauração usa o estado estruturado, não OCR.

## Schema e conteúdo
O schema 3.1 representa as 9 etapas oficiais, 81 itens de status, campos auxiliares e rodapés. UI e PDF leem a mesma fonte, reduzindo risco de divergência.

## Histórico
A finalização sempre acrescenta um novo registro. Entradas antigas são exibidas somente para leitura e possuem checksum SHA-256. A garantia é de aplicação; adulteração manual externa requer persistência/assinatura com segredo para ser impedida criptograficamente.
