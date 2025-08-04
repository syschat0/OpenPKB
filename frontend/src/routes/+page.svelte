<script>
    import DocumentTree from '$lib/components/DocumentTree.svelte';
    import MarkdownEditor from '$lib/components/MarkdownEditor.svelte';
    import ChatSidebar from '$lib/components/ChatSidebar.svelte';
    import { currentDocument } from '$lib/stores/documents.js';

    let showChatSidebar = true;

    function handleDocumentSelected(event) {
        // DocumentTree에서 문서 선택 시 처리
        console.log('Document selected:', event.detail);
    }

    function handleInsertContent(event) {
        // ChatSidebar에서 내용 삽입 요청 시 처리
        const { content } = event.detail;
        
        if ($currentDocument) {
            // 현재 문서에 내용 추가 (Phase 3에서 구현)
            console.log('Insert content:', content);
        }
    }

    function toggleChatSidebar() {
        showChatSidebar = !showChatSidebar;
    }
</script>

<svelte:head>
    <title>OpenPKB - AI-Enhanced Knowledge Base</title>
    <meta name="description" content="AI와 함께하는 스마트한 개인 지식 베이스" />
</svelte:head>

<!-- 3-Panel Layout -->
<div class="h-full flex bg-gray-50 dark:bg-gray-900">
    <!-- 좌측 사이드바: 문서 트리 -->
    <DocumentTree on:documentSelected={handleDocumentSelected} />
    
    <!-- 메인 컨텐츠: 마크다운 에디터 -->
    <div class="flex-1 flex flex-col min-w-0">
        <MarkdownEditor />
        
        <!-- 하단 상태바 -->
        <div class="flex items-center justify-between px-4 py-2 bg-gray-100 dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700 text-sm text-gray-600 dark:text-gray-400">
            <div class="flex items-center space-x-4">
                <span>OpenPKB v1.0.0</span>
                {#if $currentDocument}
                    <span>• {$currentDocument.content?.length || 0} 글자</span>
                    <span>• {$currentDocument.tags?.length || 0} 태그</span>
                {/if}
            </div>
            
            <div class="flex items-center space-x-2">
                <button
                    on:click={toggleChatSidebar}
                    class="px-2 py-1 rounded hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors {showChatSidebar ? 'bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300' : ''}"
                    title="AI 채팅 토글"
                >
                    🤖 AI 채팅
                </button>
                
                <div class="flex items-center">
                    <div class="w-2 h-2 bg-green-500 rounded-full mr-1"></div>
                    <span class="text-xs">연결됨</span>
                </div>
            </div>
        </div>
    </div>
    
    <!-- 우측 사이드바: AI 채팅 (조건적 렌더링) -->
    {#if showChatSidebar}
        <div class="transition-all duration-300 ease-in-out">
            <ChatSidebar on:insertContent={handleInsertContent} />
        </div>
    {/if}
</div>

<!-- 글로벌 에러/로딩 상태 처리 -->
<div class="fixed top-4 right-4 z-50">
    <!-- 에러 알림 -->
    <!-- <div class="bg-red-500 text-white px-4 py-2 rounded-lg shadow-lg">
        Error message here
    </div> -->
    
    <!-- 로딩 인디케이터 -->
    <!-- <div class="bg-blue-500 text-white px-4 py-2 rounded-lg shadow-lg flex items-center">
        <div class="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
        Loading...
    </div> -->
</div>

<style>
    /* 사이드바 토글 애니메이션 */
    .transition-all {
        transition: all 0.3s ease-in-out;
    }
    
    /* 전체 레이아웃이 화면을 꽉 채우도록 */
    :global(html, body) {
        height: 100%;
        margin: 0;
        padding: 0;
        overflow: hidden;
    }
    
    /* 다크 모드 스크롤바 */
    :global(::-webkit-scrollbar) {
        width: 8px;
        height: 8px;
    }
    
    :global(::-webkit-scrollbar-track) {
        background: transparent;
    }
    
    :global(::-webkit-scrollbar-thumb) {
        background: #cbd5e0;
        border-radius: 4px;
    }
    
    :global(::-webkit-scrollbar-thumb:hover) {
        background: #a0aec0;
    }
    
    @media (prefers-color-scheme: dark) {
        :global(::-webkit-scrollbar-thumb) {
            background: #4a5568;
        }
        
        :global(::-webkit-scrollbar-thumb:hover) {
            background: #2d3748;
        }
    }
</style>