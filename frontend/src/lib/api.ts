// API client for MedGemma backend

const API_BASE = '/api';

export interface AnalyzeResponse {
  content: string;
  model: string;
  latency_ms: number;
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  device: string;
}

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE) {
    this.baseUrl = baseUrl;
  }

  async analyze(images: File[], prompt: string): Promise<AnalyzeResponse> {
    const formData = new FormData();
    
    // Append each image with the field name 'images'
    images.forEach((image) => {
      console.log(`Uploading: ${image.name}, type: ${image.type}, size: ${image.size}`);
      formData.append('images', image, image.name);
    });
    
    formData.append('prompt', prompt);

    const response = await fetch(`${this.baseUrl}/analyze`, {
      method: 'POST',
      body: formData,
      // Don't set Content-Type header - browser will set it with boundary
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
  }

  async health(): Promise<HealthResponse> {
    const response = await fetch(`${this.baseUrl}/health`);
    
    if (!response.ok) {
      throw new Error(`Health check failed: ${response.status}`);
    }

    return response.json();
  }

  async getHistory(): Promise<{ conversations: any[] }> {
    const response = await fetch(`${this.baseUrl}/history`);
    
    if (!response.ok) {
      throw new Error(`Failed to fetch history: ${response.status}`);
    }

    return response.json();
  }

  async deleteConversation(id: string): Promise<void> {
    const response = await fetch(`${this.baseUrl}/history/${id}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      throw new Error(`Failed to delete conversation: ${response.status}`);
    }
  }
}

export const api = new ApiClient();
