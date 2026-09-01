# Diretrizes de qualidade e UX

O projeto foi organizado para se alinhar a princípios públicos das famílias ISO citadas, sem alegar certificação.

## ISO/IEC 25010:2023 — qualidade de produto
- separação de responsabilidades e testabilidade;
- confiabilidade do round-trip PDF/estado;
- manutenibilidade pelo schema centralizado;
- proteção contra upload inválido e parsing defensivo;
- portabilidade para Streamlit Community Cloud.

## ISO/IEC/IEEE 12207:2026 — ciclo de vida
- requisitos e decisões documentados;
- arquitetura modular;
- testes automatizados;
- configuração de dependências e deploy versionáveis;
- pontos de extensão para manutenção e migração de schema.

## ISO 9241-110:2020 — interação
- edição direta, sem formulários de múltiplas etapas;
- feedback imediato de progresso e erros;
- labels claros e controles familiares;
- estado histórico claramente bloqueado;
- consistência entre a interface e a estrutura do PDF.

## Tema e contraste

- O CSS da aplicação utiliza as variáveis nativas de tema do Streamlit para fundo, superfície secundária, texto e cor primária.
- Não há combinação fixa de fundo claro com texto herdado do Dark Mode.
- Campos preservam texto, placeholder e cursor com contraste coerente ao tema ativo.
- Foco por teclado recebe destaque visível com `var(--primary-color)`.

## Finalização diária

- A ação de finalização permanece indisponível somente enquanto a atualização obrigatória do dia estiver vazia; o campo de próximos tópicos é opcional.
- O download só existe para um estado que já foi finalizado e cujo digest ainda corresponde ao estado atual da interface.
- Qualquer edição posterior invalida o PDF anterior, evitando exportação divergente.
- Entradas históricas reimportadas são renderizadas como conteúdo de somente leitura; checkups, cabeçalho, confirmação e observações seguem editáveis.
