/// <reference types="svelte" />
import App from './App.svelte';
import './styles/global.css';

const target = document.getElementById('app');
if (target) {
  new App({ target });
}
