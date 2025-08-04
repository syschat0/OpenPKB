<script>
    import { documents, folderTree, documentActions, currentDocument } from '../stores/documents.js';
    import { createEventDispatcher } from 'svelte';

    const dispatch = createEventDispatcher();

    let expandedFolders = new Set();
    let searchTerm = '';

    // 필터된 문서 목록
    $: filteredDocuments = $documents.filter(doc => 
        doc.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
        doc.content.toLowerCase().includes(searchTerm.toLowerCase())
    );

    function toggleFolder(folderPath) {
        if (expandedFolders.has(folderPath)) {
            expandedFolders.delete(folderPath);
        } else {
            expandedFolders.add(folderPath);
        }
        expandedFolders = expandedFolders; // 반응성 트리거
    }

    function selectDocument(doc) {
        documentActions.setCurrent(doc);
        dispatch('documentSelected', doc);
    }

    function createNewDocument() {
        const newDoc = {
            title: '새 문서',
            content: '# 새 문서\n\n여기에 내용을 작성하세요...',
            folder_path: '',
            tags: []
        };
        
        documentActions.create(newDoc);
    }

    // 폴더별 문서 그룹화
    function groupDocumentsByFolder(docs) {
        const grouped = {
            '': [] // 루트 폴더
        };
        
        docs.forEach(doc => {
            const folder = doc.folder_path || '';
            if (!grouped[folder]) {
                grouped[folder] = [];
            }
            grouped[folder].push(doc);
        });
        
        return grouped;
    }

    $: groupedDocs = groupDocumentsByFolder(filteredDocuments);

    // 폴더 렌더링용 재귀 함수
    function renderFolderTree(tree, parentPath = '') {
        return Object.values(tree).map(folder => ({
            ...folder,
            fullPath: parentPath ? `${parentPath}/${folder.name}` : folder.name,
            isExpanded: expandedFolders.has(folder.path)
        }));
    }

    $: folderList = renderFolderTree($folderTree);
</script>

<div class="sidebar h-full flex flex-col">
    <!-- 헤더 -->
    <div class="p-4 border-b border-gray-200 dark:border-gray-700">
        <div class="flex items-center justify-between mb-3">
            <h1 class="text-lg font-semibold text-gray-900 dark:text-gray-100">OpenPKB</h1>
            <button 
                on:click={createNewDocument}
                class="btn-primary text-sm px-3 py-1"
                title="새 문서 만들기"
            >
                + 새 문서
            </button>
        </div>
        
        <!-- 검색 -->
        <div class="relative">
            <input
                type="text"
                placeholder="문서 검색..."
                bind:value={searchTerm}
                class="w-full px-3 py-2 text-sm border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-gray-100"
            />
            {#if searchTerm}
                <button
                    on:click={() => searchTerm = ''}
                    class="absolute right-2 top-2 text-gray-400 hover:text-gray-600"
                >
                    ×
                </button>
            {/if}
        </div>
    </div>

    <!-- 문서 트리 -->
    <div class="flex-1 overflow-y-auto p-2">
        {#if Object.keys(groupedDocs).length === 0}
            <div class="text-center text-gray-500 dark:text-gray-400 mt-8">
                <p>문서가 없습니다.</p>
                <p class="text-sm mt-1">새 문서를 만들어 시작하세요!</p>
            </div>
        {:else}
            <!-- 루트 폴더 문서들 -->
            {#if groupedDocs[''] && groupedDocs[''].length > 0}
                <div class="mb-4">
                    {#each groupedDocs[''] as doc}
                        <button
                            on:click={() => selectDocument(doc)}
                            class="w-full text-left p-2 rounded-md hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors {$currentDocument?.id === doc.id ? 'bg-blue-50 dark:bg-blue-900/30 border-l-2 border-blue-500' : ''}"
                        >
                            <div class="font-medium text-sm text-gray-900 dark:text-gray-100 truncate">
                                {doc.title}
                            </div>
                            {#if doc.tags && doc.tags.length > 0}
                                <div class="flex flex-wrap gap-1 mt-1">
                                    {#each doc.tags.slice(0, 2) as tag}
                                        <span class="text-xs px-1 py-0.5 bg-gray-200 dark:bg-gray-600 text-gray-700 dark:text-gray-300 rounded">
                                            {tag}
                                        </span>
                                    {/each}
                                    {#if doc.tags.length > 2}
                                        <span class="text-xs text-gray-500">+{doc.tags.length - 2}</span>
                                    {/if}
                                </div>
                            {/if}
                        </button>
                    {/each}
                </div>
            {/if}

            <!-- 폴더별 문서들 -->
            {#each Object.keys(groupedDocs).filter(folder => folder !== '') as folder}
                <div class="mb-2">
                    <!-- 폴더 헤더 -->
                    <button
                        on:click={() => toggleFolder(folder)}
                        class="w-full flex items-center justify-between p-2 text-left hover:bg-gray-100 dark:hover:bg-gray-700 rounded-md"
                    >
                        <div class="flex items-center">
                            <span class="mr-2 text-gray-400 transition-transform {expandedFolders.has(folder) ? 'rotate-90' : ''}">
                                ▶
                            </span>
                            <span class="font-medium text-sm text-gray-700 dark:text-gray-300">
                                📁 {folder}
                            </span>
                        </div>
                        <span class="text-xs text-gray-500 bg-gray-200 dark:bg-gray-600 px-1 py-0.5 rounded">
                            {groupedDocs[folder].length}
                        </span>
                    </button>

                    <!-- 폴더 내 문서들 -->
                    {#if expandedFolders.has(folder)}
                        <div class="ml-4 mt-1">
                            {#each groupedDocs[folder] as doc}
                                <button
                                    on:click={() => selectDocument(doc)}
                                    class="w-full text-left p-2 rounded-md hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors {$currentDocument?.id === doc.id ? 'bg-blue-50 dark:bg-blue-900/30 border-l-2 border-blue-500' : ''}"
                                >
                                    <div class="font-medium text-sm text-gray-900 dark:text-gray-100 truncate">
                                        📄 {doc.title}
                                    </div>
                                    {#if doc.tags && doc.tags.length > 0}
                                        <div class="flex flex-wrap gap-1 mt-1">
                                            {#each doc.tags.slice(0, 2) as tag}
                                                <span class="text-xs px-1 py-0.5 bg-gray-200 dark:bg-gray-600 text-gray-700 dark:text-gray-300 rounded">
                                                    {tag}
                                                </span>
                                            {/each}
                                            {#if doc.tags.length > 2}
                                                <span class="text-xs text-gray-500">+{doc.tags.length - 2}</span>
                                            {/if}
                                        </div>
                                    {/if}
                                </button>
                            {/each}
                        </div>
                    {/if}
                </div>
            {/each}
        {/if}
    </div>

    <!-- 푸터 정보 -->
    <div class="p-3 border-t border-gray-200 dark:border-gray-700">
        <div class="text-xs text-gray-500 dark:text-gray-400">
            총 {$documents.length}개 문서
        </div>
    </div>
</div>

<style>
    /* 스크롤바 스타일링 */
    .sidebar :global(.overflow-y-auto::-webkit-scrollbar) {
        width: 6px;
    }
    
    .sidebar :global(.overflow-y-auto::-webkit-scrollbar-track) {
        background: transparent;
    }
    
    .sidebar :global(.overflow-y-auto::-webkit-scrollbar-thumb) {
        background: #cbd5e0;
        border-radius: 3px;
    }
    
    .sidebar :global(.overflow-y-auto::-webkit-scrollbar-thumb:hover) {
        background: #a0aec0;
    }
    
    @media (prefers-color-scheme: dark) {
        .sidebar :global(.overflow-y-auto::-webkit-scrollbar-thumb) {
            background: #4a5568;
        }
        
        .sidebar :global(.overflow-y-auto::-webkit-scrollbar-thumb:hover) {
            background: #2d3748;
        }
    }
</style>