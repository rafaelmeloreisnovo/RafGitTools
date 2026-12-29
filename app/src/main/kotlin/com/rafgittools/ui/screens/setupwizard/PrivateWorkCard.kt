package com.rafgittools.ui.screens.setupwizard

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.rafgittools.data.drive.GoogleDriveCloudRepository
import kotlinx.coroutines.launch

/** Only existing Google Drive consent is used. No GitHub or Supabase token. */
@Composable
fun PrivateWorkCard(
    drive: GoogleDriveCloudRepository,
    token: String,
    folder: GoogleDriveCloudRepository.Selection,
    externalBusy: Boolean,
    onBusy: (Boolean) -> Unit
) {
    val scope = rememberCoroutineScope()
    var preview by remember(folder.id, token) { mutableStateOf<GoogleDriveCloudRepository.WorkPreview?>(null) }
    var result by remember(folder.id, token) { mutableStateOf<GoogleDriveCloudRepository.WorkResult?>(null) }
    var busy by remember(folder.id, token) { mutableStateOf(false) }
    var approved by remember(folder.id, token) { mutableStateOf(false) }
    var status by remember(folder.id, token) { mutableStateOf("Selecione uma pasta com WORKPLAN.tsv") }
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Oficina privada", style = MaterialTheme.typography.titleMedium)
            Text("Plano declarativo; sem execução de código baixado e sem envio ao GitHub.")
            OutlinedButton(enabled = !externalBusy && !busy && folder.id != "root", onClick = {
                approved = false; preview = null; result = null; busy = true; onBusy(true)
                scope.launch {
                    try { preview = drive.prepareWork(token, folder); status = "Plano e conteúdo validados; nenhuma gravação." }
                    catch (e: kotlinx.coroutines.CancellationException) { throw e }
                    catch (e: Exception) { status = GoogleDriveCloudRepository.safeFailureCode(e, "BLOCKED_WORK_PREVIEW") }
                    finally { busy = false; onBusy(false) }
                }
            }) { Text("Preparar / compilar plano") }
            preview?.let { p ->
                Text("SHA-256: " + p.plan.hash)
                Text("Módulos: " + p.plan.modules.size + " · " + p.plan.modules.sumOf { it.bytes } + " bytes")
                p.plan.modules.forEach { Text(it.id + " · " + it.bytes + " bytes", style = MaterialTheme.typography.bodySmall) }
                Row {
                    Checkbox(checked = approved, onCheckedChange = { approved = it }, enabled = !busy && !externalBusy)
                    Text("Autorizo esta versão do plano e um novo resultado privado na pasta.")
                }
                Button(enabled = approved && !busy && !externalBusy, onClick = {
                    approved = false; busy = true; onBusy(true)
                    scope.launch {
                        try { result = drive.executeApprovedWork(token, folder, p); status = "Resultado gravado e relido; escopo do plano apenas." }
                        catch (e: kotlinx.coroutines.CancellationException) { throw e }
                        catch (e: Exception) { status = GoogleDriveCloudRepository.safeFailureCode(e, "BLOCKED_WORK_EXECUTION_OR_READBACK") }
                        finally { busy = false; onBusy(false) }
                    }
                }) { Text("Aprovar e executar") }
            }
            Text(status)
            result?.let { r ->
                Text(r.name); Text(r.sha256)
                Text("Prévia: até 100 linhas. Resultado completo no Drive.")
                r.lines.forEach { Text(it, style = MaterialTheme.typography.bodySmall) }
            }
        }
    }
}
