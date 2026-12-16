# Regras para Agents das Ferramentas Rústicas

- Trabalhar apenas dentro de `addons/ferramentas_rusticas/`.
- Namespace: `rusticas`. Ids em minúsculo, sem acento, com underscore (`rusticas:picareta_de_pedra`).
- Os arquivos em `packs/` (itens, receitas, geometrias, attachables, animações, textura, ícones, textos) são **gerados** por `tools/gerar.py`. Para mudar um modelo, edite `tools/modelos.py` e rode o gerador; não edite os JSON gerados à mão.
- Exceções editadas à mão: `manifest.json` dos dois packs e `packs/behavior_pack/scripts/main.js`.
- Não alterar UUIDs dos manifests sem pedido explícito. Incrementar a versão dos manifests a cada build distribuído e registrar no `CHANGELOG.md`.
- Documentação em português.
