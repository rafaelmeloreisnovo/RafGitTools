package com.rafgittools.ui.screens.setupwizard

import android.app.Activity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.IntentSenderRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.google.android.gms.auth.api.identity.AuthorizationRequest
import com.google.android.gms.auth.api.identity.Identity
import com.google.android.gms.common.api.Scope
import com.rafgittools.data.drive.GoogleDriveCloudRepository
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch

/**
 * First-party Drive browser. There is NO SAF OpenDocumentTree, phone-local
 * staging, hidden-local toggle or GitHub PAT dependency in this UI.
 */
@Composable
fun GoogleDriveCloudCard() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val authorization = remember(context) { Identity.getAuthorizationClient(context) }
    val drive = remember { GoogleDriveCloudRepository() }

    var accessToken by remember { mutableStateOf<String?>(null) } // volatile, never persisted/logged
    var status by remember { mutableStateOf("GOOGLE_DRIVE_NOT_CONNECTED") }
    var busy by remember { mutableStateOf(false) }
    var publicationAuthorized by remember { mutableStateOf(false) } // per-folder; not persisted
    var items by remember { mutableStateOf<List<GoogleDriveCloudRepository.Item>>(emptyList()) }
    var nextPage by remember { mutableStateOf<String?>(null) }
    var currentPage by remember { mutableStateOf<String?>(null) }
    val pageHistory = remember { mutableStateListOf<String?>() }
    val folders = remember { mutableStateListOf(GoogleDriveCloudRepository.Selection("root", "Meu Drive")) }

    fun load(folderId: String, pageToken: String? = null, direction: Int = 0) {
        val token = accessToken
        if (busy) return
        if (token.isNullOrBlank()) {
            status = "BLOCKED_GOOGLE_DRIVE_AUTH_REQUIRED"
            return
        }
        publicationAuthorized = false
        if (direction == 0) {
            items = emptyList()
            nextPage = null
            currentPage = null
            pageHistory.clear()
        }
        busy = true
        status = "DRIVE_REST_LISTING"
        scope.launch {
            try {
                val page = drive.list(token, folderId, pageToken)
                if (accessToken != token || folders.last().id != folderId) return@launch
                if (direction > 0) pageHistory.add(currentPage)
                if (direction < 0 && pageHistory.isNotEmpty()) pageHistory.removeAt(pageHistory.lastIndex)
                currentPage = pageToken
                items = page.items
                nextPage = page.next
                status = if (nextPage == null) "DRIVE_REST_PAGE_READY"
                    else "DRIVE_REST_PAGE_PARTIAL_MORE_AVAILABLE"
            } catch (error: CancellationException) {
                throw error
            } catch (error: Exception) {
                val code = GoogleDriveCloudRepository.safeFailureCode(error, "BLOCKED_DRIVE_LISTING")
                if (code == "BLOCKED_DRIVE_HTTP_401") {
                    accessToken = null
                    items = emptyList()
                    nextPage = null
                    pageHistory.clear()
                    status = "BLOCKED_DRIVE_TOKEN_EXPIRED_RECONNECT"
                } else status = code
            } finally {
                busy = false
            }
        }
    }

    fun acceptAuthorization(token: String?) {
        if (token.isNullOrBlank()) {
            status = "BLOCKED_DRIVE_AUTH_TOKEN_VAZIO"
            return
        }
        accessToken = token
        publicationAuthorized = false
        folders.clear()
        folders.add(GoogleDriveCloudRepository.Selection("root", "Meu Drive"))
        load("root")
    }

    val consentLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.StartIntentSenderForResult()
    ) { activityResult ->
        busy = false
        val intent = activityResult.data
        if (activityResult.resultCode != Activity.RESULT_OK || intent == null) {
            status = "BLOCKED_DRIVE_CONSENT_CANCELLED"
        } else {
            val result = runCatching { authorization.getAuthorizationResultFromIntent(intent) }
            result.onSuccess { granted -> acceptAuthorization(granted.accessToken) }
                .onFailure { status = "BLOCKED_DRIVE_GOOGLE_AUTH_RESULT" }
        }
    }

    Card(modifier = Modifier.fillMaxWidth()) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text("☁️ Google Drive · pastas da nuvem",
                style = MaterialTheme.typography.titleMedium)
            Text(
                "Navegação pela API Google Drive, dentro do RafGitTools. " +
                    "Não abre seletor de arquivos do celular, não usa Google Pay e " +
                    "não copia seus ZIPs. A autorização Google é independente do PAT GitHub.",
                style = MaterialTheme.typography.bodyMedium
            )
            Text(
                "Para listar e criar índices em qualquer pasta escolhida, é solicitada " +
                    "permissão Google Drive. O Google exige configuração OAuth e, " +
                    "para distribuição pública, verificação do escopo restrito.",
                style = MaterialTheme.typography.bodySmall
            )
            Button(
                onClick = {
                    busy = true
                    status = "GOOGLE_DRIVE_AUTHORIZING"
                    val request = AuthorizationRequest.builder()
                        .setRequestedScopes(listOf(Scope(GoogleDriveCloudRepository.SCOPE)))
                        .build()
                    authorization.authorize(request)
                        .addOnSuccessListener { answer ->
                            if (answer.hasResolution()) {
                                val pending = answer.pendingIntent
                                if (pending == null) {
                                    busy = false
                                    status = "BLOCKED_DRIVE_CONSENT_UNAVAILABLE"
                                } else {
                                    runCatching {
                                        consentLauncher.launch(
                                            IntentSenderRequest.Builder(pending.intentSender).build()
                                        )
                                    }.onFailure { busy = false; status = "BLOCKED_DRIVE_CONSENT_LAUNCH" }
                                }
                            } else {
                                busy = false
                                acceptAuthorization(answer.accessToken)
                            }
                        }
                        .addOnFailureListener {
                            busy = false
                            status = "BLOCKED_GOOGLE_DRIVE_AUTH_OR_CLOUD_CONFIGURATION"
                        }
                },
                modifier = Modifier.fillMaxWidth(),
                enabled = !busy
            ) { Text(if (accessToken == null) "Conectar conta Google Drive" else "Reconectar / trocar conta Google") }

            if (accessToken != null) {
                val current = folders.last()
                Text("Pasta atual: " + folders.joinToString(" / ") { it.name },
                    style = MaterialTheme.typography.titleSmall)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(
                        enabled = !busy && folders.size > 1,
                        onClick = {
                            folders.removeAt(folders.lastIndex)
                            load(folders.last().id)
                        }
                    ) { Text("Voltar") }
                    OutlinedButton(
                        enabled = !busy,
                        onClick = { load(current.id) }
                    ) { Text("Atualizar") }
                }

                Text(
                    "Abra a pasta desejada. A indexação será desta pasta, e o " +
                        "resultado será uma NOVA subpasta HyperAtlas dentro dela no Google Drive.",
                    style = MaterialTheme.typography.bodyMedium
                )

                // Small provider page prevents nested unbounded lists in a scrolling parent.
                items.forEach { item ->
                    if (item.folder) {
                        OutlinedButton(
                            onClick = {
                                folders.add(
                                    GoogleDriveCloudRepository.Selection(
                                        item.id, item.name, item.canAddChildren
                                    )
                                )
                                load(item.id)
                            },
                            enabled = !busy,
                            modifier = Modifier.fillMaxWidth()
                        ) { Text("📁 " + item.name, maxLines = 1) }
                    } else {
                        Text("📄 " + item.name + " · " + (item.size?.toString() ?: "TOKEN_VAZIO") + " bytes",
                            style = MaterialTheme.typography.bodySmall, maxLines = 1)
                    }
                }
                if (pageHistory.isNotEmpty()) {
                    OutlinedButton(
                        onClick = { load(current.id, pageHistory.last(), -1) },
                        modifier = Modifier.fillMaxWidth(), enabled = !busy
                    ) { Text("Página anterior") }
                }
                if (nextPage != null) {
                    OutlinedButton(
                        onClick = { load(current.id, nextPage, 1) },
                        modifier = Modifier.fillMaxWidth(),
                        enabled = !busy && pageHistory.size < GoogleDriveCloudRepository.MAX_PAGES_PER_FOLDER - 1 && nextPage != currentPage
                    ) { Text("Carregar próxima página do Google Drive") }
                }

                accessToken?.let { token ->
                    key(current.id, token) {
                        PrivateWorkCard(drive, token, current, busy) { busy = it }
                    }
                }

                Text(
                    "Navegar não publica. Criar um índice grava uma subpasta remota; " +
                        "nomes e caminhos podem conter dados pessoais. Confira as permissões da pasta.",
                    style = MaterialTheme.typography.bodySmall
                )
                Text(
                    when (current.canAddChildren) {
                        true -> "Permissão de gravação confirmada pelo Google Drive para esta pasta."
                        false -> "Esta pasta abre para leitura, mas o Google informa que sua conta não pode criar itens nela. Escolha uma pasta gravável."
                        null -> "O Google não confirmou a permissão de criar itens nesta pasta. Atualize a pasta ou escolha outra; a gravação ficará bloqueada até haver confirmação."
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = if (current.canAddChildren == true) MaterialTheme.colorScheme.primary
                        else MaterialTheme.colorScheme.error
                )
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Checkbox(
                        checked = publicationAuthorized,
                        onCheckedChange = { publicationAuthorized = it },
                        enabled = !busy && current.id != "root" && current.canAddChildren == true
                    )
                    Text(
                        "Autorizo criar um índice de metadados nesta pasta remota específica.",
                        style = MaterialTheme.typography.bodySmall
                    )
                }
                Button(
                    modifier = Modifier.fillMaxWidth(),
                    enabled = !busy && publicationAuthorized && current.id != "root" &&
                        current.canAddChildren == true,
                    onClick = {
                        val token = accessToken
                        // One folder is selected by navigation; source and destination
                        // are deliberately the SAME Google Drive folder.
                        val selectedFolder = current
                        if (!token.isNullOrBlank() && publicationAuthorized &&
                            selectedFolder.id != "root" && selectedFolder.canAddChildren == true) {
                            publicationAuthorized = false
                            busy = true
                            status = "DRIVE_CLOUD_INDEXING_SELECTED_FOLDER"
                            scope.launch {
                                try {
                                    val receipt = drive.publish(token, selectedFolder, selectedFolder)
                                    status = "DRIVE_CLOUD_INDEX_VERIFIED folder=" +
                                        receipt.folderName + " records=" + receipt.records +
                                        " shards=" + receipt.shards +
                                        " manifest_sha256=" + receipt.manifestSha256
                                } catch (error: CancellationException) {
                                    throw error
                                } catch (error: Exception) {
                                    val code = GoogleDriveCloudRepository.safeFailureCode(error, "BLOCKED_DRIVE_CLOUD_INDEX")
                                    if (code == "BLOCKED_DRIVE_HTTP_401") accessToken = null
                                    status = code
                                } finally {
                                    busy = false
                                }
                            }
                        } else {
                            status = "BLOCKED_DRIVE_AUTH_OR_EXPLICIT_WRITE_CONSENT_REQUIRED"
                        }
                    }
                ) { Text("Indexar esta pasta no Google Drive") }
                Text(
                    "Somente índices de metadados. Um MANIFEST.json é criado por último, " +
                        "após conferir hashes por leitura da API Google. Os ZIPs originais " +
                        "continuam intocados e nenhum dado vai ao armazenamento do celular.",
                    style = MaterialTheme.typography.bodySmall
                )
            }
            Text(
                googleDriveStatusMessage(status),
                style = MaterialTheme.typography.bodySmall,
                color = if (status.startsWith("BLOCKED")) MaterialTheme.colorScheme.error
                    else MaterialTheme.colorScheme.onSurfaceVariant
            )
            Text("Diagnóstico: $status", style = MaterialTheme.typography.labelSmall)
        }
    }
}

private fun googleDriveStatusMessage(status: String): String = when (status) {
    "GOOGLE_DRIVE_NOT_CONNECTED" -> "Conecte sua conta Google para listar as pastas do Drive."
    "BLOCKED_DRIVE_AUTH_REQUIRED" -> "A sessão Google não está autorizada. Conecte ou reconecte sua conta."
    "BLOCKED_DRIVE_AUTH_TOKEN_VAZIO" -> "O Google não forneceu um token de acesso. Nenhuma listagem ou gravação foi feita."
    "BLOCKED_DRIVE_TOKEN_EXPIRED_RECONNECT" -> "A autorização expirou. Reconecte a conta Google e tente novamente."
    "BLOCKED_DRIVE_DESTINATION_NOT_WRITABLE" -> "A pasta selecionada não tem permissão de criação confirmada. Escolha uma pasta gravável."
    "BLOCKED_DRIVE_HTTP_403" -> "O Google recusou a solicitação. Confira o acesso da conta à pasta e a configuração/escopo OAuth do aplicativo; abrir a pasta não garante permissão para gravar."
    "BLOCKED_GOOGLE_DRIVE_AUTH_OR_CLOUD_CONFIGURATION" -> "A autorização falhou. Verifique Drive API, cliente OAuth Android, pacote e SHA-1 da variante instalada e a lista de contas de teste."
    else -> if (status.startsWith("BLOCKED_DRIVE")) {
        "O Google Drive bloqueou esta etapa. Confira o diagnóstico técnico abaixo; os arquivos de origem não são alterados."
    } else if (status.startsWith("DRIVE_") || status.startsWith("GOOGLE_DRIVE_")) {
        "Estado do Google Drive: $status"
    } else status
}
