<script lang="ts">
  import { chatStore } from '../stores/chat.svelte';
  import { api } from '../lib/api';
  import MessageBubble from './MessageBubble.svelte';

  let inputText = '';
  let messagesContainer: HTMLDivElement;

  $: messages = $chatStore.messages;
  $: images = $chatStore.images;
  $: isLoading = $chatStore.isLoading;

  async function handleSubmit(e: Event) {
    e.preventDefault();
    
    if (!inputText.trim() && images.length === 0) return;
    if (isLoading) return;

    const prompt = inputText.trim();
    const currentImages = [...images];
    
    chatStore.addMessage({
      role: 'user',
      content: prompt,
      images: currentImages.map(img => ({ url: img.url, name: img.name })),
      timestamp: new Date(),
    });

    inputText = '';
    setTimeout(() => scrollToBottom(), 50);

    chatStore.setLoading(true);
    
    try {
      const response = await api.analyze(
        currentImages.map(img => img.file),
        prompt
      );
      
      chatStore.addMessage({
        role: 'assistant',
        content: response.content,
        timestamp: new Date(),
      });

      chatStore.clearImages();
    } catch (error) {
      chatStore.addMessage({
        role: 'assistant',
        content: `Error: ${error instanceof Error ? error.message : 'Failed to analyze image'}`,
        timestamp: new Date(),
        isError: true,
      });
    } finally {
      chatStore.setLoading(false);
      setTimeout(() => scrollToBottom(), 50);
    }
  }

  function scrollToBottom() {
    if (messagesContainer) {
      messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
  }

  function handleKeyDown(e: KeyboardEvent) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  }
</script>

<div class="chat-window">
  <div class="messages" bind:this={messagesContainer}>
    {#if messages.length === 0}
      <div class="empty-state">
        <span class="empty-icon">💬</span>
        <h3 class="empty-title">Start a conversation</h3>
        <p class="empty-text">
          Upload medical images and ask questions about them.
          MedGemma can describe findings, suggest differentials, or answer VQA-style questions.
        </p>
        <div class="example-prompts">
          <p class="example-label">Example prompts:</p>
          <ul>
            <li>"Describe the findings in this chest X-ray"</li>
            <li>"Are there any abnormalities visible?"</li>
            <li>"What is the most likely diagnosis?"</li>
          </ul>
        </div>
      </div>
    {:else}
      {#each messages as message}
        <MessageBubble {message} />
      {/each}
      
      {#if isLoading}
        <div class="loading-indicator">
          <div class="loading-dots">
            <span></span>
            <span></span>
            <span></span>
          </div>
          <span class="loading-text">Analyzing...</span>
        </div>
      {/if}
    {/if}
  </div>

  <form class="input-area" on:submit={handleSubmit}>
    <div class="input-wrapper">
      <textarea
        bind:value={inputText}
        on:keydown={handleKeyDown}
        placeholder="Ask about the medical image(s)..."
        rows="1"
        class="message-input"
        disabled={isLoading}
      ></textarea>
      <button 
        type="submit" 
        class="send-button"
        disabled={isLoading || (!inputText.trim() && images.length === 0)}
      >
        {isLoading ? '...' : '→'}
      </button>
    </div>
    {#if images.length > 0}
      <p class="attached-notice">
        📎 {images.length} image(s) attached
      </p>
    {/if}
  </form>
</div>

<style>
  .chat-window {
    display: flex;
    flex-direction: column;
    height: 100%;
    background-color: var(--color-bg-secondary);
    border: 1px solid var(--color-border);
    border-radius: var(--radius-lg);
    overflow: hidden;
  }

  .messages {
    flex: 1;
    overflow-y: auto;
    padding: var(--spacing-md);
    display: flex;
    flex-direction: column;
    gap: var(--spacing-md);
  }

  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    text-align: center;
    padding: var(--spacing-xl);
  }

  .empty-icon {
    font-size: 3rem;
    margin-bottom: var(--spacing-md);
  }

  .empty-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--color-text);
    margin-bottom: var(--spacing-sm);
  }

  .empty-text {
    color: var(--color-text-secondary);
    max-width: 400px;
    margin-bottom: var(--spacing-lg);
  }

  .example-prompts {
    background-color: var(--color-bg-tertiary);
    padding: var(--spacing-md);
    border-radius: var(--radius-md);
    text-align: left;
  }

  .example-label {
    font-size: 0.875rem;
    font-weight: 500;
    color: var(--color-text-secondary);
    margin-bottom: var(--spacing-sm);
  }

  .example-prompts ul {
    list-style: none;
    padding: 0;
  }

  .example-prompts li {
    font-size: 0.875rem;
    color: var(--color-text);
    padding: var(--spacing-xs) 0;
    font-style: italic;
  }

  .loading-indicator {
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
    padding: var(--spacing-md);
    background-color: var(--color-bg-tertiary);
    border-radius: var(--radius-md);
    align-self: flex-start;
  }

  .loading-dots {
    display: flex;
    gap: 4px;
  }

  .loading-dots span {
    width: 8px;
    height: 8px;
    background-color: var(--color-primary);
    border-radius: 50%;
    animation: bounce 1.4s ease-in-out infinite;
  }

  .loading-dots span:nth-child(2) {
    animation-delay: 0.2s;
  }

  .loading-dots span:nth-child(3) {
    animation-delay: 0.4s;
  }

  @keyframes bounce {
    0%, 80%, 100% { transform: translateY(0); }
    40% { transform: translateY(-6px); }
  }

  .loading-text {
    font-size: 0.875rem;
    color: var(--color-text-secondary);
  }

  .input-area {
    padding: var(--spacing-md);
    border-top: 1px solid var(--color-border);
    background-color: var(--color-bg-tertiary);
  }

  .input-wrapper {
    display: flex;
    gap: var(--spacing-sm);
    align-items: flex-end;
  }

  .message-input {
    flex: 1;
    padding: var(--spacing-sm) var(--spacing-md);
    background-color: var(--color-bg);
    border: 1px solid var(--color-border);
    border-radius: var(--radius-md);
    color: var(--color-text);
    font-family: inherit;
    font-size: 1rem;
    resize: none;
    min-height: 44px;
    max-height: 120px;
  }

  .message-input:focus {
    outline: none;
    border-color: var(--color-primary);
  }

  .message-input::placeholder {
    color: var(--color-text-secondary);
  }

  .message-input:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }

  .send-button {
    width: 44px;
    height: 44px;
    background-color: var(--color-primary);
    color: white;
    border-radius: var(--radius-md);
    font-size: 1.25rem;
    font-weight: bold;
    transition: background-color 0.2s;
  }

  .send-button:hover:not(:disabled) {
    background-color: var(--color-primary-hover);
  }

  .send-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .attached-notice {
    font-size: 0.75rem;
    color: var(--color-accent);
    margin-top: var(--spacing-xs);
  }
</style>
