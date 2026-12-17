package com.rafgittools.ui.screens.filebrowser

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.rafgittools.data.git.JGitService
import com.rafgittools.domain.model.FileContent
import com.rafgittools.domain.model.GitBranch
import com.rafgittools.domain.model.GitFile
import com.rafgittools.domain.model.GitTag
import com.rafgittools.workspace.ContextAddState
import com.rafgittools.workspace.ContextBroker
import com.rafgittools.workspace.ResourceRef
import com.rafgittools.workspace.ResourceVisibility
import com.rafgittools.workspace.WorkspaceSessionStore
import com.rafgittools.workspace.WorkspaceTab
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.Job
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import javax.inject.Inject

/**
 * ViewModel for file browser screen.
 *
 * Closes RG6: branch/tag ref selector — browse files at any ref without
 * checking out, using JGitService.listFiles(ref) and getFileContent(ref).
 */
@HiltViewModel
class FileBrowserViewModel @Inject constructor(
    private val jGitService: JGitService,
    private val workspaceSessionStore: WorkspaceSessionStore,
    private val contextBroker: ContextBroker
) : ViewModel() {

    private val _uiState = MutableStateFlow<FileBrowserUiState>(FileBrowserUiState.Loading)
    val uiState: StateFlow<FileBrowserUiState> = _uiState.asStateFlow()

    private val _files = MutableStateFlow<List<GitFile>>(emptyList())
    val files: StateFlow<List<GitFile>> = _files.asStateFlow()

    private val _currentPath = MutableStateFlow("")
    val currentPath: StateFlow<String> = _currentPath.asStateFlow()

    private val _breadcrumbs = MutableStateFlow<List<Pair<String, String>>>(emptyList())
    val breadcrumbs: StateFlow<List<Pair<String, String>>> = _breadcrumbs.asStateFlow()

    private val _selectedFile = MutableStateFlow<GitFile?>(null)
    val selectedFile: StateFlow<GitFile?> = _selectedFile.asStateFlow()

    private val _fileContent = MutableStateFlow<FileContent?>(null)
    val fileContent: StateFlow<FileContent?> = _fileContent.asStateFlow()

    // Branch/tag ref selector (closes RG6 — P33-20/21)
    private val _currentRef = MutableStateFlow("HEAD")
    val currentRef: StateFlow<String> = _currentRef.asStateFlow()

    private val _availableBranches = MutableStateFlow<List<GitBranch>>(emptyList())
    val availableBranches: StateFlow<List<GitBranch>> = _availableBranches.asStateFlow()

    private val _availableTags = MutableStateFlow<List<GitTag>>(emptyList())
    val availableTags: StateFlow<List<GitTag>> = _availableTags.asStateFlow()

    val workspaceSession = workspaceSessionStore.state
    val contextState = contextBroker.state

    private val _contextStatus = MutableStateFlow<String?>(null)
    val contextStatus: StateFlow<String?> = _contextStatus.asStateFlow()

    private var repoPath: String = ""
    private var requestGeneration = 0L
    private var contentJob: Job? = null
    private var refsJob: Job? = null

    private fun invalidateContent(): Long {
        contentJob?.cancel()
        _selectedFile.value = null
        _fileContent.value = null
        return ++requestGeneration
    }

    fun loadRepository(path: String) {
        refsJob?.cancel()
        repoPath = path
        _currentRef.value = "HEAD"
        _availableBranches.value = emptyList()
        _availableTags.value = emptyList()
        refsJob = viewModelScope.launch {
            val branches = jGitService.getBranches(path)
            if (!isActive || repoPath != path) return@launch
            branches.onSuccess { _availableBranches.value = it }
            val tags = jGitService.listTags(path)
            if (!isActive || repoPath != path) return@launch
            tags.onSuccess { _availableTags.value = it }
        }
        navigateTo("")
    }

    fun switchRef(ref: String) {
        _currentRef.value = ref
        navigateTo("")
    }

    fun navigateTo(path: String) {
        val generation = invalidateContent()
        val targetRepo = repoPath
        val targetRef = _currentRef.value
        _uiState.value = FileBrowserUiState.Loading
        _currentPath.value = path
        _files.value = emptyList()
        updateBreadcrumbs(path)
        contentJob = viewModelScope.launch {
            val result = jGitService.listFiles(targetRepo, path, ref = targetRef)
            if (!isActive || requestGeneration != generation) return@launch
            result.onSuccess { fileList ->
                _files.value = fileList
                _uiState.value = FileBrowserUiState.FileList
            }.onFailure { error ->
                _uiState.value = FileBrowserUiState.Error(error.message ?: "Failed to load files")
            }
        }
    }

    fun navigateUp() {
        val parentPath = _currentPath.value
            .trimEnd('/')
            .substringBeforeLast("/", "")
        navigateTo(parentPath)
    }

    fun openFile(file: GitFile) {
        if (file.isDirectory) {
            navigateTo(file.path)
            return
        }
        val generation = invalidateContent()
        val targetRepo = repoPath
        val targetRef = _currentRef.value
        _uiState.value = FileBrowserUiState.Loading
        _selectedFile.value = file
        contentJob = viewModelScope.launch {
            val result = jGitService.getFileContent(targetRepo, file.path, ref = targetRef)
            if (!isActive || requestGeneration != generation) return@launch
            result.onSuccess { content ->
                if (file.sha != null && file.sha != content.objectId) {
                    _uiState.value = FileBrowserUiState.Error("Git reference changed. Refresh the file list.")
                    return@onSuccess
                }
                workspaceSessionStore.openTab(
                    resource = ResourceRef(
                        provider = "LOCAL_GIT",
                        repositoryOrCorpus = targetRepo,
                        refOrGeneration = targetRef,
                        pathOrLocator = file.path,
                        objectId = content.objectId,
                        visibility = ResourceVisibility.LOCAL_ONLY
                    ),
                    title = file.name,
                    baseObjectId = content.objectId
                )
                _fileContent.value = content
                _uiState.value = FileBrowserUiState.FileView
            }.onFailure { error ->
                _uiState.value = FileBrowserUiState.Error(error.message ?: "Failed to load file content")
            }
        }
    }

    fun activateWorkspaceTab(tabId: String) {
        val tab = workspaceSessionStore.activateTab(tabId) ?: return
        loadWorkspaceTab(tab)
    }

    fun closeWorkspaceTab(tabId: String) {
        val wasActive = workspaceSessionStore.state.value.activeTabId == tabId
        val next = workspaceSessionStore.closeTab(tabId)
        if (!wasActive) return
        if (next == null) {
            closeFile()
        } else {
            loadWorkspaceTab(next)
        }
    }

    fun navigateWorkspaceBack() {
        workspaceSessionStore.navigateBack()?.let(::loadWorkspaceTab)
    }

    fun navigateWorkspaceForward() {
        workspaceSessionStore.navigateForward()?.let(::loadWorkspaceTab)
    }

    private fun loadWorkspaceTab(tab: WorkspaceTab) {
        val generation = invalidateContent()
        val resource = tab.resource
        if (resource.provider != "LOCAL_GIT") {
            _uiState.value = FileBrowserUiState.Error(
                "Workspace provider not wired in FileBrowser: ${resource.provider}"
            )
            return
        }

        val targetRepoPath = resource.repositoryOrCorpus
        val targetRef = resource.refOrGeneration
        val targetPath = resource.pathOrLocator
        val targetParent = targetPath.substringBeforeLast("/", "")

        if (repoPath != targetRepoPath) {
            refsJob?.cancel()
            _availableBranches.value = emptyList()
            _availableTags.value = emptyList()
        }
        repoPath = targetRepoPath
        _currentRef.value = targetRef
        _currentPath.value = targetParent
        updateBreadcrumbs(targetParent)

        _uiState.value = FileBrowserUiState.Loading
        contentJob = viewModelScope.launch {
            val result = jGitService.getFileContent(targetRepoPath, targetPath, ref = targetRef)
            if (!isActive || requestGeneration != generation) return@launch
            result.onSuccess { content ->
                    if (resource.objectId != null && resource.objectId != content.objectId) {
                        _uiState.value = FileBrowserUiState.Error("Git reference changed. Reopen the file from its current tree.")
                        return@onSuccess
                    }
                    _selectedFile.value = GitFile(
                        name = content.name,
                        path = content.path,
                        isDirectory = false,
                        size = content.size,
                        mode = "",
                        sha = content.objectId
                    )
                    _fileContent.value = content
                    _uiState.value = FileBrowserUiState.FileView
                }
                .onFailure { error ->
                    _uiState.value = FileBrowserUiState.Error(
                        error.message ?: "Failed to reload workspace tab"
                    )
                }
        }
    }

    fun addCurrentFileToContext() {
        val tab = workspaceSessionStore.state.value.activeTab
            ?: return setContextStatus("TOKEN_VAZIO: no active workspace resource")
        val content = _fileContent.value
            ?: return setContextStatus("TOKEN_VAZIO: no loaded file content")

        if (tab.resource.provider != "LOCAL_GIT" ||
            tab.resource.repositoryOrCorpus != repoPath ||
            tab.resource.refOrGeneration != _currentRef.value ||
            tab.resource.pathOrLocator != content.path ||
            tab.resource.objectId != content.objectId) {
            return setContextStatus("Context rejected: active resource does not match displayed file")
        }
        val outcome = contextBroker.addText(
            resource = tab.resource,
            text = content.content,
            isBinary = content.isBinary
        )
        val message = when (outcome.state) {
            ContextAddState.ADDED -> "Context added"
            ContextAddState.ALREADY_PRESENT -> "Already in context"
            ContextAddState.REJECTED_EMPTY -> "Context rejected: empty file"
            ContextAddState.REJECTED_BINARY -> "Context rejected: binary file"
            ContextAddState.REJECTED_SEGMENT_LIMIT ->
                "Context rejected: file exceeds ${ContextBroker.MAX_SEGMENT_CHARS} characters"
            ContextAddState.REJECTED_TOTAL_LIMIT ->
                "Context rejected: bundle exceeds ${ContextBroker.MAX_TOTAL_CHARS} characters"
            ContextAddState.REJECTED_COUNT_LIMIT ->
                "Context rejected: maximum ${ContextBroker.MAX_SEGMENTS} segments"
        }
        setContextStatus(message)
    }

    fun clearContextStatus() {
        _contextStatus.value = null
    }

    private fun setContextStatus(message: String) {
        _contextStatus.value = message
    }

    fun closeFile() {
        invalidateContent()
        if (repoPath.isNotEmpty()) {
            navigateTo(_currentPath.value)
        } else {
            _uiState.value = FileBrowserUiState.FileList
        }
    }

    fun refresh() {
        if (_selectedFile.value != null) {
            _selectedFile.value?.let { openFile(it) }
        } else {
            navigateTo(_currentPath.value)
        }
    }

    private fun updateBreadcrumbs(path: String) {
        if (path.isEmpty()) {
            _breadcrumbs.value = emptyList()
            return
        }

        val parts = path.split("/")
        val crumbs = mutableListOf<Pair<String, String>>()
        var currentCrumbPath = ""

        for (part in parts) {
            if (part.isNotEmpty()) {
                currentCrumbPath = if (currentCrumbPath.isEmpty()) part else "$currentCrumbPath/$part"
                crumbs.add(part to currentCrumbPath)
            }
        }

        _breadcrumbs.value = crumbs
    }
}

sealed class FileBrowserUiState {
    object Loading : FileBrowserUiState()
    object FileList : FileBrowserUiState()
    object FileView : FileBrowserUiState()
    data class Error(val message: String) : FileBrowserUiState()
}
