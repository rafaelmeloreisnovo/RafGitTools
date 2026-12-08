package com.rafgittools

import android.net.Uri
import android.os.Bundle
import android.widget.Toast
import androidx.activity.viewModels
import androidx.lifecycle.ViewModel
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import com.rafgittools.bridge.AgentWorkspaceExportGate
import com.rafgittools.bridge.AgentWorkspaceReturnGate
import com.rafgittools.navigator.DeltaEmptyOmegaPiMu
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Checkbox
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.rafgittools.ui.theme.RafGitToolsTheme
import org.json.JSONObject
import org.json.JSONArray
import java.security.MessageDigest
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone
import java.util.UUID

/**
 * First operational slice of the RAFAELIA agent workspace.
 *
 * Commands are proposals, never shell scripts. This activity does not connect
 * to model APIs, GitHub admin, Supabase service-role or background workers.
 * Android's Storage Access Framework lets the user choose a Drive folder
 * without storing a Google credential or downloading their corpus.
 */
class AgentWorkspaceActivity : ComponentActivity() {
    private val exportState: AgentWorkspaceExportState by viewModels()

    private val createDocument =
        registerForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri: Uri? ->
            val snapshot = exportState.pending
            exportState.pending = null
            if (uri == null || snapshot == null) {
                exportState.busy = false
                if (uri != null) Toast.makeText(this, "Proposta não recuperada; exportação não confirmada", Toast.LENGTH_LONG).show()
                return@registerForActivityResult
            }
            lifecycleScope.launch {
                try {
                    withContext(Dispatchers.IO) {
                        AgentWorkspaceExportGate.writeAndVerify(snapshot,
                            { contentResolver.openOutputStream(uri, "w") },
                            { contentResolver.openInputStream(uri)?.buffered() })
                    }
                    Toast.makeText(this@AgentWorkspaceActivity, "Bytes conferidos por SAF; ainda não executado", Toast.LENGTH_LONG).show()
                } catch (cancelled: CancellationException) {
                    throw cancelled
                } catch (_: Exception) {
                    Toast.makeText(this@AgentWorkspaceActivity, "Exportação não confirmada; verifique o destino antes de repetir", Toast.LENGTH_LONG).show()
                } finally {
                    exportState.busy = false
                }
            }
        }

    private val openReceipt =
        registerForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
            val binding = exportState.returnBinding
            exportState.returnBinding = null
            if (uri == null || binding == null) {
                exportState.busy = false
                exportState.returnStatus = "TOKEN_VAZIO — retorno não selecionado ou contexto perdido"
                return@registerForActivityResult
            }
            lifecycleScope.launch {
                try {
                    val matched = withContext(Dispatchers.IO) {
                        contentResolver.openInputStream(uri)?.buffered()?.use {
                            AgentWorkspaceReturnGate.matches(it, binding.first, binding.second)
                        } ?: false
                    }
                    exportState.returnStatus = if (matched)
                        "ADMISSION_MATCH_ONLY — origem não autenticada; execução não comprovada"
                    else "BLOCKED — recibo divergente ou não canônico"
                } catch (cancelled: CancellationException) {
                    exportState.returnStatus = "TOKEN_VAZIO — leitura interrompida"
                    throw cancelled
                } catch (_: Exception) {
                    exportState.returnStatus = "BLOCKED — leitura não confirmada"
                } finally {
                    exportState.busy = false
                }
            }
        }

    private fun inspectReturn(proposal: String) {
        if (exportState.busy || exportState.proposedJson != proposal) return
        try {
            val obj = JSONObject(proposal)
            val binding = obj.getString("interaction_id") to obj.getString("intent_sha256")
            AgentWorkspaceReturnGate.expected(binding.first, binding.second)
            exportState.returnBinding = binding
            exportState.returnStatus = "TOKEN_VAZIO — aguardando seleção"
            exportState.busy = true
            openReceipt.launch(arrayOf("application/json", "text/plain"))
        } catch (_: Exception) {
            exportState.returnBinding = null
            exportState.busy = false
            exportState.returnStatus = "BLOCKED — não foi possível abrir o retorno"
        }
    }

    private fun export(snapshot: String, filename: String) {
        if (exportState.busy) return
        try {
            AgentWorkspaceExportGate.payload(snapshot)
            exportState.pending = snapshot
            exportState.busy = true
            createDocument.launch(filename)
        } catch (_: Exception) {
            exportState.pending = null
            exportState.busy = false
            Toast.makeText(this, "Exportação não iniciada", Toast.LENGTH_LONG).show()
        }
    }

    @OptIn(ExperimentalMaterial3Api::class)
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            RafGitToolsTheme {
                val intent = exportState.intent
                val proposedJson = exportState.proposedJson
                val valid = intent.isNotBlank() &&
                    intent.toByteArray(Charsets.UTF_8).size <= MAX_INTENT_BYTES
                val readyToExport = proposedJson != null && intent.trim() == exportState.preparedIntent

                Surface(modifier = Modifier.fillMaxSize()) {
                    Scaffold(topBar = { TopAppBar(title = { Text("RAFAELIA Agent Workspace") }) }) { padding ->
                        Column(
                            modifier = Modifier.fillMaxSize()
                                .padding(padding)
                                .verticalScroll(rememberScrollState())
                                .padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(12.dp)
                        ) {
                            Text("Escreva seu comando", style = MaterialTheme.typography.titleMedium)
                            Text(
                                "A proposta só será exportada depois da sua revisão. " +
                                    "Nenhum agente ou build será acionado nesta etapa.",
                                style = MaterialTheme.typography.bodySmall
                            )
                            OutlinedTextField(
                                value = intent,
                                onValueChange = { exportState.editIntent(it) },
                                enabled = !exportState.busy,
                                label = { Text("Intenção / tarefa") },
                                minLines = 4,
                                modifier = Modifier.fillMaxWidth()
                            )
                            Text(
                                "Destino inicial: rafaelmeloreisnovo/RafGitTools. " +
                                    "Não inclua PATs, senhas ou dados privados no comando.",
                                style = MaterialTheme.typography.bodySmall
                            )
                            Button(
                                enabled = valid && !exportState.busy && !readyToExport,
                                onClick = {
                                    val prepared = intent.trim()
                                    val proposal = envelope(prepared)
                                    exportState.prepare(prepared, proposal)
                                }
                            ) { Text("Preparar proposta para revisão") }
                            proposedJson?.let { proposal ->
                                Text("Estado: PENDING_HUMAN / NOT_EXECUTED")
                                Text(proposal, style = MaterialTheme.typography.bodySmall)
                                Button(
                                    enabled = readyToExport && !exportState.busy,
                                    onClick = {
                                        val id = JSONObject(proposal).getString("interaction_id")
                                        export(proposal, "RAFAELIA-REQ-$id.json")
                                    }
                                ) { Text("Salvar JSON no Drive ou armazenamento escolhido") }
                                exportState.gapState?.gaps?.singleOrNull()?.let { gap ->
                                    Text("Δ∅: ${gap.gapId} — ABERTO")
                                    Text(gap.reason, style = MaterialTheme.typography.bodySmall)
                                }
                                Button(enabled = readyToExport && !exportState.busy,
                                    onClick = { inspectReturn(proposal) }) {
                                    Text("Selecionar recibo de admissão (SAF)")
                                }
                                Text(exportState.returnStatus, style = MaterialTheme.typography.bodySmall)
                                Text("Conferir um recibo de admissão não encerra a lacuna nem autoriza execução.",
                                    style = MaterialTheme.typography.bodySmall)
                            }
                            Spacer(Modifier.height(8.dp))
                            ScopedDrivePlanPanel { plan ->
                                val id = JSONObject(plan).getString("request_id")
                                export(plan, "RAFAELIA-SCOPE-$id.json")
                            }
                            Spacer(Modifier.height(8.dp))
                            Text(
                                "A exportação é somente um envelope de intenção. " +
                                    "Uma aprovação confiável, um executor autenticado e " +
                                    "receipts verificados continuam obrigatórios.",
                                style = MaterialTheme.typography.bodySmall
                            )
                        }
                    }
                }
            }
        }
    }

    private fun envelope(intent: String): String {
        require(intent.isNotBlank() && intent.toByteArray(Charsets.UTF_8).size <= MAX_INTENT_BYTES)
        val sha = MessageDigest.getInstance("SHA-256")
            .digest(intent.toByteArray(Charsets.UTF_8))
            .joinToString("") { "%02x".format(it.toInt() and 0xff) }
        return JSONObject()
            .put("schema", "rafaelia.agent-interaction.v1")
            .put("interaction_id", UUID.randomUUID().toString())
            .put("origin", "RAFGITTOOLS_APK")
            .put("target_repository", "rafaelmeloreisnovo/RafGitTools")
            .put("requested_action", "PROPOSE_CHANGE")
            .put("intent", intent)
            .put("intent_sha256", sha)
            .put("created_at_utc", SimpleDateFormat(
                "yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US
            ).apply { timeZone = TimeZone.getTimeZone("UTC") }.format(Date()))
            .put("approval_state", "PENDING_HUMAN")
            .put("execution_state", "NOT_EXECUTED")
            .put("claim_allowed", false)
            .put("receipt_ref", "TOKEN_VAZIO")
            .toString(2)
    }

    private companion object {
        const val MAX_INTENT_BYTES = 4096
    }
}

@androidx.compose.runtime.Composable
private fun ScopedDrivePlanPanel(export: (String) -> Unit) {
    var root by remember { mutableStateOf("") }
    var query by remember { mutableStateOf("") }
    var selected by remember { mutableStateOf(setOf<String>()) }
    var plan by remember { mutableStateOf<String?>(null) }
    val operations = listOf("LIST", "TREE", "FIND_NAME", "INDEX_LEXICAL_NAME")
    val valid = root.matches(Regex("[A-Za-z0-9_-]{1,64}")) && selected.isNotEmpty() &&
        (("FIND_NAME" in selected) == query.isNotBlank()) &&
        query.toByteArray(Charsets.UTF_8).size <= 256 && query.none { it.code < 32 }
    Text("Sandbox Drive — escopo privado", style = MaterialTheme.typography.titleMedium)
    Text("Selecione operações de metadados. Nenhuma execução, leitura ou aprovação remota ocorre nesta tela.")
    OutlinedTextField(value = root, onValueChange = { root = it; plan = null },
        label = { Text("Alias da raiz autorizado pelo operador") }, modifier = Modifier.fillMaxWidth())
    operations.forEach { op ->
        Row {
            Checkbox(checked = op in selected, onCheckedChange = { checked ->
                selected = if (checked) selected + op else selected - op
                if ("FIND_NAME" !in selected) query = ""
                plan = null
            })
            Text(op)
        }
    }
    if ("FIND_NAME" in selected) {
        OutlinedTextField(value = query, onValueChange = { query = it; plan = null },
            label = { Text("Buscar no nome, não no conteúdo") }, modifier = Modifier.fillMaxWidth())
    }
    Text("Limites: profundidade 2, até 500 itens, validade de 15 minutos. Sem conteúdo bruto.")
    Button(enabled = valid, onClick = {
        plan = JSONObject().put("schema", "rafaelia.scoped-drive-plan.v1")
            .put("request_id", UUID.randomUUID().toString())
            .put("root_alias", root)
            .put("operations", JSONArray(selected.sorted()))
            .put("query", query)
            .put("depth", 2).put("max_items", 500)
            .put("expires_at", System.currentTimeMillis() / 1000 + 900)
            .put("claim_allowed", false).toString(2)
    }) { Text("Revisar plano de escopo") }
    plan?.let { snapshot ->
        Text(snapshot, style = MaterialTheme.typography.bodySmall)
        Button(onClick = { export(snapshot) }) { Text("Enviar plano para aprovação") }
    }
    Text("O operador autenticado deve validar a raiz, confirmar o hash e emitir a autorização. O APK não possui a chave do broker.")
}

/** In-memory only: no proposal body in saved-instance-state or disk. */
class AgentWorkspaceExportState : ViewModel() {
    var pending: String? = null
    var busy by mutableStateOf(false)
    var intent by mutableStateOf("")
        private set
    var preparedIntent by mutableStateOf("")
        private set
    var proposedJson by mutableStateOf<String?>(null)
        private set
    var returnBinding: Pair<String, String>? = null
    var returnStatus by mutableStateOf("TOKEN_VAZIO — recibo não observado")
    var gapState by mutableStateOf<DeltaEmptyOmegaPiMu.State?>(null)
        private set

    fun editIntent(value: String) {
        if (busy || value == intent) return
        intent = value
        preparedIntent = ""
        proposedJson = null
        gapState = null // current UI projection only; exported proposals remain untouched
        returnStatus = "TOKEN_VAZIO — nova intenção"
    }

    fun prepare(prepared: String, proposal: String) {
        check(!busy && prepared == intent.trim())
        val obj = JSONObject(proposal)
        val id = obj.getString("interaction_id")
        val binding = obj.getString("intent_sha256")
        AgentWorkspaceReturnGate.expected(id, binding)
        val gap = DeltaEmptyOmegaPiMu.TokenVazio(
            gapId = "EXECUTION-$id",
            reason = "Aprovação e execução ainda não comprovadas",
            expectedRef = "execution-receipt:$id",
            closureRoute = "human-reviewed authenticated evidence"
        )
        val state = DeltaEmptyOmegaPiMu.apply(
            DeltaEmptyOmegaPiMu.State("workspace:$id"),
            DeltaEmptyOmegaPiMu.Delta(
                deltaId = "open:$id",
                kind = DeltaEmptyOmegaPiMu.DeltaKind.TOKEN_VAZIO_OPEN,
                muId = id,
                provenance = DeltaEmptyOmegaPiMu.Provenance("workspace:proposal:$id"),
                gap = gap
            )
        )
        preparedIntent = prepared
        proposedJson = proposal
        gapState = state
        returnStatus = "TOKEN_VAZIO — recibo não observado"
    }
}
