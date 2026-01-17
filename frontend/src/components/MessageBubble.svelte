<script lang="ts">
  import type { Message } from '../stores/chat.svelte';

  export let message: Message;

  function formatTime(date: Date): string {
    return date.toLocaleTimeString('en-US', { 
      hour: 'numeric', 
      minute: '2-digit',
      hour12: true 
    });
  }
</script>

<div class="message" class:user={message.role === 'user'} class:error={message.isError}>
  <div class="message-header">
    <span class="message-role">
      {message.role === 'user' ? 'You' : 'MedGemma'}
    </span>
    <span class="message-time">{formatTime(message.timestamp)}</span>
  </div>

  {#if message.images && message.images.length > 0}
    <div class="message-images">
      {#each message.images as image}
        <img src={image.url} alt={image.name} class="message-image" />
      {/each}
    </div>
  {/if}

  {#if message.content}
    <div class="message-content">
      {message.content}
    </div>
  {/if}
</div>

<style>
  .message {
    max-width: 85%;
    padding: var(--spacing-md);
    border-radius: var(--radius-lg);
    background-color: var(--color-bg-tertiary);
  }

  .message.user {
    align-self: flex-end;
    background-color: var(--color-primary);
  }

  .message.error .message-content {
    color: var(--color-error);
  }

  .message-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--spacing-sm);
  }

  .message-role {
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--color-text-secondary);
  }

  .user .message-role {
    color: rgba(255, 255, 255, 0.7);
  }

  .message-time {
    font-size: 0.75rem;
    color: var(--color-text-secondary);
  }

  .user .message-time {
    color: rgba(255, 255, 255, 0.6);
  }

  .message-images {
    display: flex;
    flex-wrap: wrap;
    gap: var(--spacing-sm);
    margin-bottom: var(--spacing-sm);
  }

  .message-image {
    max-width: 200px;
    max-height: 200px;
    border-radius: var(--radius-sm);
    object-fit: cover;
  }

  .message-content {
    color: var(--color-text);
    line-height: 1.6;
    white-space: pre-wrap;
    word-wrap: break-word;
  }

  .user .message-content {
    color: white;
  }
</style>
