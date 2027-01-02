# RAFGITTOOLS_UI_NAVIGATION_MAP

- Status: ATIVO
- Última atualização: 2026-05-27

## Mapa de navegação real (preenchido)

| Rota | Tela | Origem principal | Dependência auth | Estado |
|---|---|---|---|---|
| `auth` | AuthScreen | boot quando não autenticado | não | REAL_ATIVO |
| `home` | HomeScreen | pós-auth/splash | sim (ou offline) | REAL_ATIVO |
| `repository_list` | RepositoryListScreen | home | sim | REAL_ATIVO |
| `repository_detail/{repoPath}` | RepositoryDetailScreen | repository_list | sim | REAL_ATIVO |
| `commit_list/{repoPath}` | CommitListScreen | repository_detail | sim | REAL_ATIVO |
| `commit_detail/{repoPath}/{commitSha}` | CommitDetailScreen | commit_list | sim | REAL_ATIVO |
| `branch_list/{repoPath}` | BranchListScreen | repository_detail | sim | REAL_ATIVO |
| `settings` | SettingsScreen | home/menu | não obrigatório | REAL_ATIVO |
| `notifications` | NotificationsScreen | home/menu | sim | REAL_ATIVO |
| `terminal/{repoPath}` | TerminalScreen | repository_detail | não obrigatório | PARCIAL (hardening pendente) |
| `create_issue/{owner}/{repo}` | CreateIssueScreen | issue_list | sim | REAL_ATIVO |
| `create_pr/{owner}/{repo}` | CreatePullRequestScreen | pr_list | sim | REAL_ATIVO |

## Fluxos críticos

- Auth -> Home: liberado por `AuthUiState.Success` ou `AuthUiState.Offline`.
- Offline -> Home: permitido, carregando estado local sem chamada obrigatória à API.
- Logout -> Auth: limpa cache/token e retorna para fluxo de autenticação.

## Home source navigation — reconciled 2027-01-02

The current Home source strip is **GitHub → Local → Drive**:

| Home tab | Active content | Evidence boundary |
|---|---|---|
| GitHub | Scoped remote repository list and connectivity controls | GitHub session and provider permissions |
| Local | `LocalRepositoryList`: cloned repositories registered on this device, local inventory and local storage checks | Device-local repository registry; not a cloud copy |
| Drive | Inner tabs: `Nuvem · API` and `Arquivos e processamento` | Separate Google Drive REST/OAuth and Android SAF workflows |

The Drive inner tab **Nuvem · API** opens `GoogleDriveCloudCard` for Google AuthorizationClient + Drive REST folder browsing. The **Arquivos e processamento** tab reconnects the existing `DriveBridgeContent` (SAF intake, NOVOexport queue, private GitHub/Drive publication planning). Neither workflow runs merely by selecting a tab; provider writes still require their own explicit controls and gates.

Raf Actions is reachable from the Home top-bar Play icon and its separate launcher activity. The source tab state is explicitly mapped to indices 0/1/2; Local is not an alias for Drive.

**Device validation remains separate:** source reachability does not prove the exact APK was installed or that Google OAuth, SAF grants, GitHub token scopes or a real device action succeeded.

## Contextual screen entry points — 2027-01-02

- **Local repository manager:** Home → Local → **Gerenciar repositórios locais e clonar** → `RepositoryListScreen` → `AddRepositoryScreen` or `RepositoryDetailScreen`.
- **Pull requests:** Home → GitHub repository → Issues top-bar overflow → **Pull requests** → `PullRequestListScreen` → `PullRequestDetailScreen` / create.
- **Releases:** Home → GitHub repository → Issues top-bar overflow → **Releases** → `ReleasesScreen` → `ReleaseDetailScreen`.
- **Agent Workspace:** Home top bar → tree/workspace icon → `AgentWorkspaceActivity`.
- **Profile:** Search result user selection → `ProfileScreen`.
- **RafGitFS:** separate **RafGitFS** launcher entry → profiles → repository storage → virtual file browser/viewer/settings.
