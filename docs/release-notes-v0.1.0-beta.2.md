# Unython v0.1.0-beta.2 — piloto de campo

Primeira versão beta do Unython para um piloto de campo monitorado.

## Incluído

- Operação por evento, vendas e caixa, estoque, agendamentos e doações.
- Permissões por módulo e configuração da organização.
- Auditoria operacional e migrações PostgreSQL versionadas.
- Interface React responsiva e instalável como PWA.

## Instalação

Baixe e extraia `unython-0.1.0-beta.2.zip`. O arquivo inclui a SPA compilada; Node.js/npm não são necessários na máquina de instalação. São necessários Python 3.11+ e PostgreSQL 14+.

Siga o guia **Instalação para piloto** no README para configurar o PostgreSQL, preencher `config/secrets.toml` e `.env`, instalar `requirements-lock.txt`, aplicar migrações e iniciar com `--no-reload`. Use HTTPS antes de inserir dados reais.

## Atenção

Esta versão é beta e deve ser usada em um piloto acompanhado. Faça backup antes de atualizar e valide a restauração. O teste de integração limpa as tabelas do banco; nunca use o banco de produção como `TEST_DATABASE_URL`.

Esta revisão também corrige a consulta legada de agendamentos e valida o fluxo completo de integração no CI.
