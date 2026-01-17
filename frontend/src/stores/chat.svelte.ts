import { writable } from 'svelte/store';

export interface ImageData {
  file: File;
  url: string;
  name: string;
}

export interface MessageImage {
  url: string;
  name: string;
}

export interface Message {
  role: 'user' | 'assistant';
  content: string;
  images?: MessageImage[];
  timestamp: Date;
  isError?: boolean;
}

function createChatStore() {
  const { subscribe, set, update } = writable<{
    messages: Message[];
    images: ImageData[];
    isLoading: boolean;
  }>({
    messages: [],
    images: [],
    isLoading: false,
  });

  return {
    subscribe,
    addMessage: (message: Message) => update(s => ({ ...s, messages: [...s.messages, message] })),
    clearMessages: () => update(s => ({ ...s, messages: [] })),
    addImage: (image: ImageData) => update(s => ({ ...s, images: [...s.images, image] })),
    removeImage: (index: number) => update(s => ({ ...s, images: s.images.filter((_, i) => i !== index) })),
    clearImages: () => update(s => ({ ...s, images: [] })),
    setLoading: (loading: boolean) => update(s => ({ ...s, isLoading: loading })),
  };
}

export const chatStore = createChatStore();
