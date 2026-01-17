<script lang="ts">
  import Header from './components/Header.svelte';
  import ChatWindow from './components/ChatWindow.svelte';
  import ImageUpload from './components/ImageUpload.svelte';
  import Disclaimer from './components/Disclaimer.svelte';

  let showDisclaimer = true;

  function acceptDisclaimer() {
    showDisclaimer = false;
  }
</script>

<div class="app">
  {#if showDisclaimer}
    <Disclaimer onAccept={acceptDisclaimer} />
  {:else}
    <Header />
    <main class="main">
      <div class="container">
        <div class="chat-layout">
          <aside class="sidebar">
            <ImageUpload />
          </aside>
          <section class="chat-section">
            <ChatWindow />
          </section>
        </div>
      </div>
    </main>
  {/if}
</div>

<style>
  .app {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }

  .main {
    flex: 1;
    display: flex;
    flex-direction: column;
    padding: var(--spacing-md);
  }

  .container {
    max-width: 1400px;
    width: 100%;
    margin: 0 auto;
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .chat-layout {
    display: grid;
    grid-template-columns: 320px 1fr;
    gap: var(--spacing-lg);
    flex: 1;
    min-height: 0;
  }

  .sidebar {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-md);
  }

  .chat-section {
    display: flex;
    flex-direction: column;
    min-height: 0;
  }

  @media (max-width: 900px) {
    .chat-layout {
      grid-template-columns: 1fr;
      grid-template-rows: auto 1fr;
    }

    .sidebar {
      max-height: 300px;
    }
  }
</style>
