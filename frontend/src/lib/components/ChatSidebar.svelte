<script>
    import { createEventDispatcher } from 'svelte';

    const dispatch = createEventDispatcher();

    let chatMessage = '';
    let chatHistory = [];
    let isLoading = false;

    function sendMessage() {
        if (!chatMessage.trim()) return;

        // Phase 3에서 구현 예정
        const userMessage = {
            role: 'user',
            content: chatMessage,
            timestamp: new Date()
        };

        chatHistory = [...chatHistory, userMessage];

        // 임시 응답 (Phase 3에서 실제 AI 응답으로 교체)
        const aiResponse = {
            role: 'assistant',
            content: 'AI 채팅 기능은 Phase 3에서 구현 예정입니다. 지금은 UI만 준비된 상태입니다.',
            timestamp: new Date()
        };

        setTimeout(() => {
            chatHistory = [...chatHistory, aiResponse];
        }, 1000);

        chatMessage = '';
    }

    function insertToDocument(content) {
        dispatch('insertContent', { content });
    }

    function handleKeydown(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            sendMessage();
        }
    }
</script>

<div class="chat-sidebar">
    <!-- 헤더 -->
    <div class="p-4 border-b border-gray-200 dark:border-gray-700">
        <h2 class="text-lg font-semibold text-gray-900 dark:text-gray-100">AI 어시스턴트</h2>
        <p class="text-sm text-gray-600 dark:text-gray-400 mt-1">
            질문하고 응답을 문서에 삽입하세요
        </p>
    </div>

    <!-- 채팅 내역 -->
    <div class="flex-1 overflow-y-auto p-4 space-y-4">
        {#if chatHistory.length === 0}
            <div class="text-center text-gray-500 dark:text-gray-400 mt-8">
                <div class="text-4xl mb-4">🤖</div>
                <p class="text-sm">AI와 대화를 시작하세요!</p>
                <p class="text-xs mt-2 text-gray-400">
                    Phase 3에서 실제 AI 기능이 구현됩니다
                </p>
            </div>
        {:else}
            {#each chatHistory as message}
                <div class="flex {message.role === 'user' ? 'justify-end' : 'justify-start'}">
                    <div class="max-w-xs lg:max-w-md">
                        <div class="flex items-start space-x-2 {message.role === 'user' ? 'flex-row-reverse space-x-reverse' : ''}">
                            <!-- 아바타 -->
                            <div class="flex-shrink-0 w-8 h-8 rounded-full {message.role === 'user' ? 'bg-blue-500' : 'bg-gray-500'} flex items-center justify-center text-white text-sm">
                                {message.role === 'user' ? '👤' : '🤖'}
                            </div>
                            
                            <!-- 메시지 -->
                            <div class="relative">
                                <div class="px-4 py-2 rounded-lg {message.role === 'user' ? 'bg-blue-500 text-white' : 'bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100'}">
                                    <p class="text-sm whitespace-pre-wrap">{message.content}</p>
                                </div>
                                
                                <!-- AI 메시지에만 삽입 버튼 표시 -->
                                {#if message.role === 'assistant'}
                                    <button
                                        on:click={() => insertToDocument(message.content)}
                                        class="absolute -bottom-6 right-0 text-xs px-2 py-1 bg-green-500 text-white rounded hover:bg-green-600 transition-colors"
                                        title="문서에 삽입"
                                    >
                                        📄 삽입
                                    </button>
                                {/if}
                                
                                <div class="text-xs text-gray-500 dark:text-gray-400 mt-1 {message.role === 'user' ? 'text-right' : 'text-left'}">
                                    {message.timestamp.toLocaleTimeString()}
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            {/each}
        {/if}
        
        {#if isLoading}
            <div class="flex justify-start">
                <div class="flex items-center space-x-2 text-gray-500">
                    <div class="w-8 h-8 rounded-full bg-gray-500 flex items-center justify-center text-white text-sm">
                        🤖
                    </div>
                    <div class="bg-gray-100 dark:bg-gray-700 px-4 py-2 rounded-lg">
                        <div class="flex space-x-1">
                            <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                            <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                            <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                        </div>
                    </div>
                </div>
            </div>
        {/if}
    </div>

    <!-- 입력 영역 -->
    <div class="p-4 border-t border-gray-200 dark:border-gray-700">
        <div class="flex space-x-2">
            <textarea
                bind:value={chatMessage}
                on:keydown={handleKeydown}
                placeholder="AI에게 질문하거나 요청하세요..."
                rows="2"
                class="flex-1 resize-none border border-gray-300 dark:border-gray-600 rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-gray-100"
            ></textarea>
            <button
                on:click={sendMessage}
                disabled={!chatMessage.trim() || isLoading}
                class="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
                전송
            </button>
        </div>
        <div class="text-xs text-gray-500 dark:text-gray-400 mt-2">
            Enter로 전송, Shift+Enter로 줄바꿈
        </div>
    </div>
</div>

<style>
    .chat-sidebar :global(.overflow-y-auto::-webkit-scrollbar) {
        width: 6px;
    }
    
    .chat-sidebar :global(.overflow-y-auto::-webkit-scrollbar-track) {
        background: transparent;
    }
    
    .chat-sidebar :global(.overflow-y-auto::-webkit-scrollbar-thumb) {
        background: #cbd5e0;
        border-radius: 3px;
    }
    
    .chat-sidebar :global(.overflow-y-auto::-webkit-scrollbar-thumb:hover) {
        background: #a0aec0;
    }
    
    @media (prefers-color-scheme: dark) {
        .chat-sidebar :global(.overflow-y-auto::-webkit-scrollbar-thumb) {
            background: #4a5568;
        }
        
        .chat-sidebar :global(.overflow-y-auto::-webkit-scrollbar-thumb:hover) {
            background: #2d3748;
        }
    }
</style>