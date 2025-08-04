<script>
    import { marked } from 'marked';
    import { currentDocument, documentActions } from '../stores/documents.js';
    import { createEventDispatcher, onMount } from 'svelte';

    const dispatch = createEventDispatcher();

    let isPreviewMode = false;
    let editingTitle = false;
    let titleInput;
    let contentTextarea;
    let saveTimeout;

    // 현재 편집 중인 문서의 로컬 상태
    let localTitle = '';
    let localContent = '';
    let localFolderPath = '';
    let localTags = [];

    // 마크다운 설정
    marked.setOptions({
        breaks: true,
        gfm: true,
    });

    // 현재 문서 변경 시 로컬 상태 업데이트
    $: if ($currentDocument) {
        localTitle = $currentDocument.title || '';
        localContent = $currentDocument.content || '';
        localFolderPath = $currentDocument.folder_path || '';
        localTags = $currentDocument.tags || [];
    }

    // 자동 저장 (디바운싱)
    function scheduleAutoSave() {
        if (saveTimeout) {
            clearTimeout(saveTimeout);
        }
        
        saveTimeout = setTimeout(() => {
            if ($currentDocument) {
                saveDocument();
            }
        }, 2000); // 2초 후 자동 저장
    }

    async function saveDocument() {
        if (!$currentDocument) return;

        const updates = {
            title: localTitle,
            content: localContent,
            folder_path: localFolderPath,
            tags: localTags
        };

        await documentActions.update($currentDocument.id, updates);
    }

    function handleTitleEdit() {
        editingTitle = true;
        setTimeout(() => {
            if (titleInput) {
                titleInput.focus();
                titleInput.select();
            }
        }, 10);
    }

    function handleTitleSave() {
        editingTitle = false;
        scheduleAutoSave();
    }

    function handleTitleKeydown(event) {
        if (event.key === 'Enter') {
            handleTitleSave();
        } else if (event.key === 'Escape') {
            localTitle = $currentDocument?.title || '';
            editingTitle = false;
        }
    }

    function handleContentChange() {
        scheduleAutoSave();
    }

    function togglePreview() {
        isPreviewMode = !isPreviewMode;
    }

    function insertText(before, after = '') {
        if (!contentTextarea) return;

        const start = contentTextarea.selectionStart;
        const end = contentTextarea.selectionEnd;
        const selectedText = localContent.substring(start, end);
        
        const newText = before + selectedText + after;
        localContent = localContent.substring(0, start) + newText + localContent.substring(end);
        
        // 커서 위치 복원
        setTimeout(() => {
            if (contentTextarea) {
                const newCursorPos = start + before.length + selectedText.length;
                contentTextarea.focus();
                contentTextarea.setSelectionRange(newCursorPos, newCursorPos);
            }
        }, 10);
        
        scheduleAutoSave();
    }

    function addTag() {
        const tag = prompt('새 태그를 입력하세요:');
        if (tag && tag.trim() && !localTags.includes(tag.trim())) {
            localTags = [...localTags, tag.trim()];
            scheduleAutoSave();
        }
    }

    function removeTag(tagToRemove) {
        localTags = localTags.filter(tag => tag !== tagToRemove);
        scheduleAutoSave();
    }

    // 컴포넌트 언마운트 시 자동 저장 타이머 정리
    onMount(() => {
        return () => {
            if (saveTimeout) {
                clearTimeout(saveTimeout);
            }
        };
    });

    // 마크다운 렌더링
    $: renderedContent = localContent ? marked(localContent) : '<p class="text-gray-500">내용이 없습니다...</p>';
</script>

<div class="main-content">
    {#if $currentDocument}
        <!-- 헤더 -->
        <div class="border-b border-gray-200 dark:border-gray-700 p-4">
            <div class="flex items-center justify-between mb-3">
                <!-- 제목 편집 -->
                <div class="flex-1 mr-4">
                    {#if editingTitle}
                        <input
                            bind:this={titleInput}
                            bind:value={localTitle}
                            on:blur={handleTitleSave}
                            on:keydown={handleTitleKeydown}
                            class="text-xl font-bold bg-transparent border-b-2 border-blue-500 focus:outline-none w-full text-gray-900 dark:text-gray-100"
                            placeholder="문서 제목"
                        />
                    {:else}
                        <h1
                            on:click={handleTitleEdit}
                            class="text-xl font-bold cursor-pointer hover:text-blue-600 dark:hover:text-blue-400 text-gray-900 dark:text-gray-100"
                            title="클릭하여 제목 편집"
                        >
                            {localTitle || '제목 없음'}
                        </h1>
                    {/if}
                </div>

                <!-- 도구 버튼들 -->
                <div class="flex items-center space-x-2">
                    <button
                        on:click={togglePreview}
                        class="btn-secondary text-sm {isPreviewMode ? 'bg-blue-100 dark:bg-blue-900' : ''}"
                    >
                        {isPreviewMode ? '편집' : '미리보기'}
                    </button>
                    
                    <button
                        on:click={saveDocument}
                        class="btn-primary text-sm"
                        title="수동 저장"
                    >
                        💾 저장
                    </button>
                </div>
            </div>

            <!-- 메타 정보 -->
            <div class="flex items-center justify-between text-sm text-gray-600 dark:text-gray-400">
                <div class="flex items-center space-x-4">
                    <!-- 폴더 경로 -->
                    <div class="flex items-center">
                        <span class="mr-1">📁</span>
                        <input
                            bind:value={localFolderPath}
                            on:input={scheduleAutoSave}
                            placeholder="폴더/경로"
                            class="bg-transparent border-none focus:outline-none focus:ring-1 focus:ring-blue-500 rounded px-1"
                        />
                    </div>

                    <!-- 태그 -->
                    <div class="flex items-center space-x-1">
                        <span>🏷️</span>
                        {#each localTags as tag}
                            <span class="inline-flex items-center px-2 py-1 text-xs bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 rounded-full">
                                {tag}
                                <button
                                    on:click={() => removeTag(tag)}
                                    class="ml-1 text-blue-600 hover:text-blue-800"
                                >
                                    ×
                                </button>
                            </span>
                        {/each}
                        <button
                            on:click={addTag}
                            class="text-xs px-2 py-1 border border-dashed border-gray-400 rounded-full hover:border-blue-500"
                        >
                            + 태그
                        </button>
                    </div>
                </div>

                <!-- 문서 정보 -->
                <div class="text-xs">
                    최종 수정: {new Date($currentDocument.updated_at).toLocaleString()}
                </div>
            </div>
        </div>

        <!-- 도구 모음 (편집 모드에서만) -->
        {#if !isPreviewMode}
            <div class="border-b border-gray-200 dark:border-gray-700 p-2">
                <div class="flex items-center space-x-1">
                    <button
                        on:click={() => insertText('**', '**')}
                        class="px-2 py-1 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-700"
                        title="굵게"
                    >
                        <strong>B</strong>
                    </button>
                    <button
                        on:click={() => insertText('*', '*')}
                        class="px-2 py-1 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-700 italic"
                        title="기울임"
                    >
                        I
                    </button>
                    <button
                        on:click={() => insertText('`', '`')}
                        class="px-2 py-1 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-700 font-mono"
                        title="인라인 코드"
                    >
                        code
                    </button>
                    <div class="border-l border-gray-300 dark:border-gray-600 h-6 mx-2"></div>
                    <button
                        on:click={() => insertText('# ', '')}
                        class="px-2 py-1 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-700"
                        title="제목 1"
                    >
                        H1
                    </button>
                    <button
                        on:click={() => insertText('## ', '')}
                        class="px-2 py-1 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-700"
                        title="제목 2"
                    >
                        H2
                    </button>
                    <button
                        on:click={() => insertText('- ', '')}
                        class="px-2 py-1 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-700"
                        title="목록"
                    >
                        • List
                    </button>
                    <button
                        on:click={() => insertText('> ', '')}
                        class="px-2 py-1 text-sm rounded hover:bg-gray-100 dark:hover:bg-gray-700"
                        title="인용"
                    >
                        " Quote
                    </button>
                </div>
            </div>
        {/if}

        <!-- 편집기 또는 미리보기 -->
        <div class="editor-pane">
            {#if isPreviewMode}
                <!-- 미리보기 모드 -->
                <div class="markdown-preview h-full overflow-y-auto">
                    {@html renderedContent}
                </div>
            {:else}
                <!-- 편집 모드 -->
                <textarea
                    bind:this={contentTextarea}
                    bind:value={localContent}
                    on:input={handleContentChange}
                    placeholder="여기에 마크다운으로 내용을 작성하세요...

예시:
# 제목
## 부제목

**굵은 글씨**와 *기울임*

- 목록 항목 1
- 목록 항목 2

```javascript
console.log('코드 블록');
```

> 인용문

[링크](https://example.com)"
                    class="w-full h-full resize-none border-none focus:outline-none markdown-editor bg-transparent text-gray-900 dark:text-gray-100"
                ></textarea>
            {/if}
        </div>
    {:else}
        <!-- 문서가 선택되지 않은 상태 -->
        <div class="flex items-center justify-center h-full text-center">
            <div class="max-w-md">
                <div class="text-6xl mb-4">📝</div>
                <h2 class="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-2">
                    OpenPKB에 오신 것을 환영합니다!
                </h2>
                <p class="text-gray-600 dark:text-gray-400 mb-4">
                    AI와 함께하는 스마트한 지식 관리 시스템입니다.
                </p>
                <p class="text-sm text-gray-500 dark:text-gray-500">
                    좌측에서 문서를 선택하거나 새 문서를 만들어 시작하세요.
                </p>
            </div>
        </div>
    {/if}
</div>

<style>
    .markdown-editor {
        font-family: 'SF Mono', 'Monaco', 'Inconsolata', 'Roboto Mono', monospace;
        line-height: 1.6;
    }
    
    .markdown-preview {
        line-height: 1.7;
    }
    
    .markdown-preview :global(h1) {
        @apply text-2xl font-bold mt-6 mb-4 text-gray-900 dark:text-gray-100;
    }
    
    .markdown-preview :global(h2) {
        @apply text-xl font-semibold mt-5 mb-3 text-gray-900 dark:text-gray-100;
    }
    
    .markdown-preview :global(h3) {
        @apply text-lg font-medium mt-4 mb-2 text-gray-900 dark:text-gray-100;
    }
    
    .markdown-preview :global(p) {
        @apply mb-4 text-gray-700 dark:text-gray-300;
    }
    
    .markdown-preview :global(ul) {
        @apply mb-4 ml-6 list-disc text-gray-700 dark:text-gray-300;
    }
    
    .markdown-preview :global(ol) {
        @apply mb-4 ml-6 list-decimal text-gray-700 dark:text-gray-300;
    }
    
    .markdown-preview :global(li) {
        @apply mb-1;
    }
    
    .markdown-preview :global(blockquote) {
        @apply border-l-4 border-gray-300 dark:border-gray-600 pl-4 italic my-4 text-gray-600 dark:text-gray-400;
    }
    
    .markdown-preview :global(code) {
        @apply bg-gray-100 dark:bg-gray-800 px-1 py-0.5 rounded text-sm font-mono;
    }
    
    .markdown-preview :global(pre) {
        @apply bg-gray-100 dark:bg-gray-800 p-4 rounded-lg overflow-x-auto my-4;
    }
    
    .markdown-preview :global(pre code) {
        @apply bg-transparent p-0;
    }
    
    .markdown-preview :global(a) {
        @apply text-blue-600 dark:text-blue-400 hover:underline;
    }
    
    .markdown-preview :global(table) {
        @apply w-full border-collapse border border-gray-300 dark:border-gray-600 my-4;
    }
    
    .markdown-preview :global(th) {
        @apply border border-gray-300 dark:border-gray-600 px-4 py-2 bg-gray-50 dark:bg-gray-700 font-medium;
    }
    
    .markdown-preview :global(td) {
        @apply border border-gray-300 dark:border-gray-600 px-4 py-2;
    }
</style>