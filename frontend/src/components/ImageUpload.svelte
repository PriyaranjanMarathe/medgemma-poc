<script lang="ts">
  import { chatStore } from '../stores/chat.svelte';

  let dragActive = false;
  let fileInput: HTMLInputElement;

  $: images = $chatStore.images;

  function handleDragOver(e: DragEvent) {
    e.preventDefault();
    dragActive = true;
  }

  function handleDragLeave(e: DragEvent) {
    e.preventDefault();
    dragActive = false;
  }

  function handleDrop(e: DragEvent) {
    e.preventDefault();
    dragActive = false;
    
    const files = e.dataTransfer?.files;
    if (files) {
      handleFiles(files);
    }
  }

  function handleFileSelect(e: Event) {
    const input = e.target as HTMLInputElement;
    if (input.files) {
      handleFiles(input.files);
    }
  }

  function handleFiles(files: FileList) {
    const validTypes = ['image/png', 'image/jpeg', 'image/webp', 'application/dicom'];
    
    for (const file of files) {
      if (validTypes.includes(file.type) || file.name.endsWith('.dcm')) {
        const url = URL.createObjectURL(file);
        chatStore.addImage({ file, url, name: file.name });
      }
    }
  }

  function removeImage(index: number) {
    const image = images[index];
    if (image) {
      URL.revokeObjectURL(image.url);
      chatStore.removeImage(index);
    }
  }

  function clearAll() {
    images.forEach(img => URL.revokeObjectURL(img.url));
    chatStore.clearImages();
  }
</script>

<div class="upload-container">
  <h3 class="upload-title">Medical Images</h3>
  
  <div 
    class="drop-zone"
    class:active={dragActive}
    on:dragover={handleDragOver}
    on:dragleave={handleDragLeave}
    on:drop={handleDrop}
    on:click={() => fileInput.click()}
    on:keydown={(e) => e.key === 'Enter' && fileInput.click()}
    role="button"
    tabindex="0"
  >
    <input
      bind:this={fileInput}
      type="file"
      accept="image/png,image/jpeg,image/webp,.dcm"
      multiple
      on:change={handleFileSelect}
      class="file-input"
    />
    <div class="drop-content">
      <span class="drop-icon">📁</span>
      <p class="drop-text">Drop images here</p>
      <p class="drop-subtext">or click to browse</p>
      <p class="drop-formats">PNG, JPEG, WebP, DICOM</p>
    </div>
  </div>

  {#if images.length > 0}
    <div class="image-list">
      <div class="image-list-header">
        <span class="image-count">{images.length} image(s)</span>
        <button class="clear-button" on:click={clearAll}>Clear all</button>
      </div>
      
      <div class="image-grid">
        {#each images as image, index}
          <div class="image-item">
            <img src={image.url} alt={image.name} class="image-preview" />
            <button 
              class="remove-button" 
              on:click={() => removeImage(index)}
              aria-label="Remove image"
            >
              ×
            </button>
            <span class="image-name" title={image.name}>{image.name}</span>
          </div>
        {/each}
      </div>
    </div>
  {/if}
</div>

<style>
  .upload-container {
    background-color: var(--color-bg-secondary);
    border: 1px solid var(--color-border);
    border-radius: var(--radius-lg);
    padding: var(--spacing-md);
  }

  .upload-title {
    font-size: 0.875rem;
    font-weight: 600;
    color: var(--color-text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: var(--spacing-md);
  }

  .drop-zone {
    border: 2px dashed var(--color-border);
    border-radius: var(--radius-md);
    padding: var(--spacing-lg);
    text-align: center;
    cursor: pointer;
    transition: all 0.2s;
  }

  .drop-zone:hover,
  .drop-zone.active {
    border-color: var(--color-primary);
    background-color: rgba(59, 130, 246, 0.1);
  }

  .file-input {
    display: none;
  }

  .drop-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--spacing-xs);
  }

  .drop-icon {
    font-size: 2rem;
  }

  .drop-text {
    font-weight: 500;
    color: var(--color-text);
  }

  .drop-subtext {
    font-size: 0.875rem;
    color: var(--color-text-secondary);
  }

  .drop-formats {
    font-size: 0.75rem;
    color: var(--color-text-secondary);
    margin-top: var(--spacing-xs);
  }

  .image-list {
    margin-top: var(--spacing-md);
  }

  .image-list-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--spacing-sm);
  }

  .image-count {
    font-size: 0.875rem;
    color: var(--color-text-secondary);
  }

  .clear-button {
    font-size: 0.75rem;
    color: var(--color-error);
    padding: var(--spacing-xs) var(--spacing-sm);
  }

  .clear-button:hover {
    text-decoration: underline;
  }

  .image-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: var(--spacing-sm);
  }

  .image-item {
    position: relative;
    aspect-ratio: 1;
    border-radius: var(--radius-sm);
    overflow: hidden;
    background-color: var(--color-bg-tertiary);
  }

  .image-preview {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .remove-button {
    position: absolute;
    top: 4px;
    right: 4px;
    width: 20px;
    height: 20px;
    background-color: var(--color-error);
    color: white;
    border-radius: 50%;
    font-size: 14px;
    line-height: 1;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .image-name {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    padding: var(--spacing-xs);
    background: linear-gradient(transparent, rgba(0,0,0,0.8));
    font-size: 0.625rem;
    color: white;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
</style>
