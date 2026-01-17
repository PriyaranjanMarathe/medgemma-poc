<script lang="ts">
  export let onAccept: () => void;
</script>

<div class="disclaimer-overlay">
  <div class="disclaimer-modal">
    <div class="disclaimer-icon">⚠️</div>
    <h2 class="disclaimer-title">Important Notice</h2>
    
    <div class="disclaimer-content">
      <p class="disclaimer-warning">
        <strong>EXPERIMENTAL RESEARCH TOOL ONLY</strong>
      </p>
      
      <ul class="disclaimer-list">
        <li>Outputs may contain hallucinations, factual errors, or dangerous suggestions</li>
        <li>NOT VALIDATED FOR CLINICAL USE</li>
        <li>Do not use for diagnosis, treatment, or patient care</li>
        <li>Always consult qualified healthcare professionals for medical decisions</li>
      </ul>

      <p class="disclaimer-note">
        This application uses MedGemma, a multimodal medical AI model. 
        It is intended for research and educational purposes only.
        By proceeding, you acknowledge these limitations.
      </p>
    </div>

    <button class="accept-button" on:click={onAccept}>
      I Understand — Continue
    </button>
  </div>
</div>

<style>
  .disclaimer-overlay {
    position: fixed;
    inset: 0;
    background-color: rgba(0, 0, 0, 0.8);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: var(--spacing-md);
    z-index: 1000;
  }

  .disclaimer-modal {
    background-color: var(--color-bg-secondary);
    border: 1px solid var(--color-border);
    border-radius: var(--radius-lg);
    padding: var(--spacing-xl);
    max-width: 500px;
    width: 100%;
    text-align: center;
  }

  .disclaimer-icon {
    font-size: 3rem;
    margin-bottom: var(--spacing-md);
  }

  .disclaimer-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--color-text);
    margin-bottom: var(--spacing-lg);
  }

  .disclaimer-content {
    text-align: left;
    margin-bottom: var(--spacing-lg);
  }

  .disclaimer-warning {
    color: var(--color-warning);
    text-align: center;
    margin-bottom: var(--spacing-md);
    font-size: 1.1rem;
  }

  .disclaimer-list {
    list-style: none;
    padding: 0;
    margin-bottom: var(--spacing-md);
  }

  .disclaimer-list li {
    padding: var(--spacing-sm) 0;
    padding-left: var(--spacing-lg);
    position: relative;
    color: var(--color-text-secondary);
    font-size: 0.95rem;
  }

  .disclaimer-list li::before {
    content: '•';
    position: absolute;
    left: 0;
    color: var(--color-error);
    font-weight: bold;
  }

  .disclaimer-note {
    color: var(--color-text-secondary);
    font-size: 0.875rem;
    line-height: 1.6;
    border-top: 1px solid var(--color-border);
    padding-top: var(--spacing-md);
  }

  .accept-button {
    width: 100%;
    padding: var(--spacing-md) var(--spacing-lg);
    background-color: var(--color-primary);
    color: white;
    font-size: 1rem;
    font-weight: 600;
    border-radius: var(--radius-md);
    transition: background-color 0.2s;
  }

  .accept-button:hover {
    background-color: var(--color-primary-hover);
  }
</style>
