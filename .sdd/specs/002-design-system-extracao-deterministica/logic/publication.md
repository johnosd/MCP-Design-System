# Logic — publicação, lock e recuperação

A autorização de sobrescrita refere-se ao design system derivado do site. Não reaproveitar a publicação exclusiva/sufixada de capturas. Public API: DesignSystemPublisher.transaction(site_key) -> PublicationTransaction; tx.publish(package_dir,generated_files=tuple) -> Path; recover(site_key). O replace injetável é colaborador público de filesystem, utilizado pelo contrato de interrupção.

## Fronteiras e ownership

- output_root padrão PROJECT_ROOT/design-system/original; cache padrão PROJECT_ROOT/.cache/design-system. Precisam estar no mesmo volume para renames previstos; rejeitar combinação incompatível.
- site_id é codificação sem colisão do site_key; ambos são validados novamente antes de I/O. Nunca usar site_key arbitrária como caminho.
- Novo pacote somente com design-system.html, tokens.css, tokens.json, generation-report.json e ds-assets/ ou ds-components/. Manifesto próprio .design-system-manifest.json é escrito pelo publisher. Não permitir path absoluto, .., device Windows, symlink/junction nem arquivo fora das raízes.
- Conservar index.html, assets/ e outros arquivos preexistentes não gerados.
- design-system.html e nomes fixos de exports/relatório são a superfície derivada autorizada a substituir; namespace novo colidindo com arquivo desconhecido sem ownership gera erro em vez de tomar posse.
- Manifesto antigo só autoriza remoção de paths da allowlist gerada. Manifesto malicioso não pode classificar index.html, assets/, ../ ou outra raiz como propriedade do gerador.

## Lock

Lock não bloqueante por site em arquivo de cache, mantido durante recuperação, geração e commit. Windows: lock de byte pelo SO (msvcrt), não um .lock “existente significa ocupado” nem PID sozinho. POSIX, se suportado, usa equivalente de SO. Handle fechado libera lock inclusive em morte do processo; arquivo pode continuar existindo. Duas instâncias do publisher na mesma thread também devem colidir (C4).

Tentativa concorrente -> SiteBusyError; HTTP 409 com job existente quando conhecido. Não enfileirar sem feedback. Fonte de outro site não conflita. Leitores persistentes adquirem o mesmo lock para resolver recuperação; se site ocupado, retornar 409/423 temporário ou servir snapshot já resolvido sem misturar arquivos. A UI mostra que há geração em curso.

## Preparação

1. Inventariar destino e reparse points, manifesto e fingerprint dos arquivos a preservar.
2. Preparar candidato completo em cache/transações/<uuid>/candidate, copiando os arquivos não gerados do destino. Verificar limites e espaço; sem hardlinks para arquivos que serão escritos.
3. Remover no candidato apenas ownership antigo validado; inserir os novos arquivos gerados, substituindo os nomes fixos permitidos.
4. Escrever manifesto atual com paths e hashes. Validar mínimos do pacote e paths; publisher não exige semântica completa do relatório simplificado dos contratos.
5. Revalidar fingerprint do destino antes do commit para detectar edição externa durante cópia. Se mudou, erro sem alterar destino.
6. Gravar journal durável prepared com site_key/site_id, geração/transação, target relativo, candidate/backup relativos e estado/identificadores esperados.

O candidato inclui todos os arquivos necessários; não pode depender de pacote em outra raiz depois do commit. Não alterar os arquivos de package_dir de entrada do publisher.

## Commit e falha

```text
sob lock:
  journal preparado e flushed
  se target existe: replace(target, backup privado); registrar old_moved
  replace(candidate, target)
  registrar committed durável com identidade da nova árvore
  limpar backup/transação próprios; manter só resultado atual
```

Não há janela de leitura pela API sem a disciplina de lock/recuperação. Acesso direto ao arquivo pode ter intervalo sem destino após queda; recuperar antes de declarar disponível. Não prometer atomicidade de duas renames.

Exceção operacional antes de committed: restaurar backup se o target ainda não foi instalado; se nova árvore já foi instalada mas journal não committed, identificar árvore pelo manifesto e resolver determinísticamente, mantendo uma árvore completa (nunca combinar arquivos). Não sobrescrever destino de identidade desconhecida aparecido de fora; registrar conflito para revisão.

Interrupção BaseException/morte pode deixar journal. finally libera handle; não apagar backup necessário. C4 injeta BaseException na instalação de candidate depois de old_moved; nova instância recover deve restaurar byte a byte a geração A antes de aceitar B.

## Recuperação

No startup, antes de listagem/abertura persistente e no início de transaction:
- validar journal, propriedade, paths absolutos resolvidos e volume;
- adquirir lock do site; se ocupado, não forçar nem matar processo;
- target ausente + backup válido -> restaurar backup;
- target corresponde ao novo manifesto instalado -> confirmar commit e limpar backup;
- prepared + target antigo intacto -> descartar candidato próprio;
- estado incompleto/identidade divergente -> manter backups e retornar conflito explicado;
- recuperação idempotente; nenhum journal autoriza apagar arquivos fora da transação/site.

Limpezas recursivas no Windows verificam sempre caminhos absolutos resolvidos e propriedade. Cache não é histórico: backup existe apenas enquanto necessário à recuperação e é removido após commit/rollback íntegro. Usuário vê um único destino do site, sem -2/-3.

## Testes adicionais obrigatórios

Além de C3/C4: processo real termina entre renames; lock entre dois processos; falha na primeira e segunda rename, falha no journal, backup inválido, arquivo aberto impedindo rename, manifesto com traversal, junction no destino, colisões de identidade, acervo com arquivo não gerado e edição externa. Testes só em TemporaryDirectory, nunca em design-system/original real.
