# Checklist Inteligente de Implantação ERP — Objetivo Sistemas

Web app em Python + Streamlit, sem banco de dados, com edição direta do checklist, histórico diário imutável na interface e persistência transportável pelo próprio PDF.

## 1. Arquitetura de pastas

```text
checklist_implantacao_erp/
├── app.py
├── requirements.txt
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
│   ├── pdf_generator.py
│   ├── pdf_parser.py
│   ├── state_manager.py
│   └── validators.py
├── tests/
│   ├── test_history.py
│   ├── test_roundtrip.py
│   └── test_validation.py
└── docs/
    ├── architecture.md
    └── quality.md
```

## 2. Regra de persistência

Não existe banco de dados. O estado vive em `st.session_state` durante o uso e é persistido no PDF exportado.

O gerador cria o PDF visual A4 landscape e insere o arquivo `checklist_state.json` dentro do próprio PDF. Uma cópia compactada também é gravada em metadados. Ao reimportar, o parser recupera o JSON e repopula a interface.

Essa estratégia é muito mais confiável do que tentar inferir checkboxes e textos pelas coordenadas do PDF.

## 3. Histórico diário

Para gerar um novo PDF é obrigatório preencher exatamente os dois campos de atualização diária. Ao finalizar:

- um novo registro é acrescentado ao histórico;
- registros anteriores continuam somente leitura;
- o PDF é regenerado com o histórico;
- o download é liberado.

O PDF mantém duas páginas principais. Se o histórico crescer além da área legível da página 2, páginas de continuação são adicionadas automaticamente para não perder informação nem reduzir a fonte a um tamanho impraticável.


## 3.1 Interface Light / Dark / System

O app não força mais fundo ou cor de texto fixos. Os componentes customizados usam as variáveis de tema do próprio Streamlit:

- `var(--background-color)`
- `var(--secondary-background-color)`
- `var(--text-color)`
- `var(--primary-color)`

Assim, a troca entre **System**, **Light** e **Dark** mantém títulos, rótulos, checkboxes, campos de texto, observações e histórico legíveis. O arquivo `.streamlit/config.toml` define somente a cor institucional primária e a fonte; a paleta de fundo/texto fica sob controle do tema ativo do Streamlit.

A edição não usa `st.form`: checkboxes respondem com um clique e campos de texto/observações são editáveis diretamente ao receber foco.

## 4. Ajustar o checklist oficial

O checklist original não está acoplado ao código. Para trocar os títulos e itens pelos textos exatos do documento oficial, altere somente:

`config/checklist_schema.py`

As 9 etapas e os campos do cabeçalho ficam centralizados nesse arquivo.

## 5. Executar localmente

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

O navegador abrirá normalmente em `http://localhost:8501`.

## 6. Rodar testes

Instale pytest apenas no ambiente de desenvolvimento:

```bash
pip install pytest
pytest -q
```

O teste principal valida o ciclo completo: estado -> PDF -> importação -> estado.

## 7. Deploy no Streamlit Community Cloud

1. Crie um repositório GitHub.
2. Envie todos os arquivos desta pasta para a raiz do repositório.
3. Confirme que `requirements.txt` e `.streamlit/config.toml` estão versionados.
4. No Streamlit Community Cloud, crie um novo app apontando para o repositório.
5. Defina `app.py` como entrypoint.
6. Use uma versão de Python compatível com as dependências do `requirements.txt`.
7. Faça o deploy.

Não é necessário `packages.txt`, banco, volume persistente ou serviço externo para esta versão.

## 8. Limitações deliberadas

- PDFs externos ou PDFs antigos sem o estado JSON embutido não podem ser restaurados fielmente de forma genérica.
- A imutabilidade histórica é aplicada pela interface. Sem uma fonte persistente externa ou assinatura HMAC com segredo do servidor, não é possível impedir que alguém tecnicamente altere o arquivo PDF fora da aplicação.
- O conteúdo-base das 9 etapas é um modelo funcional; substitua-o pelo texto oficial em `config/checklist_schema.py` quando o PDF original estiver disponível.
