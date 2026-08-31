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
