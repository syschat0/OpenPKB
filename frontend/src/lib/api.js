/**
 * OpenPKB API 클라이언트
 * 백엔드 FastAPI 서버와 통신
 */

const API_BASE_URL = 'http://localhost:8000';

class OpenPKBAPI {
    constructor(baseURL = API_BASE_URL) {
        this.baseURL = baseURL;
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
            ...options,
        };

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.detail || `HTTP ${response.status}: ${response.statusText}`);
            }

            return await response.json();
        } catch (error) {
            console.error(`API Error [${endpoint}]:`, error);
            throw error;
        }
    }

    // 헬스 체크
    async healthCheck() {
        return this.request('/api/health');
    }

    // 문서 관리
    async getDocuments(folder = null) {
        const queryParams = folder ? `?folder=${encodeURIComponent(folder)}` : '';
        return this.request(`/api/documents${queryParams}`);
    }

    async getDocument(id) {
        return this.request(`/api/documents/${id}`);
    }

    async createDocument(document) {
        return this.request('/api/documents', {
            method: 'POST',
            body: JSON.stringify(document),
        });
    }

    async updateDocument(id, document) {
        return this.request(`/api/documents/${id}`, {
            method: 'PUT',
            body: JSON.stringify(document),
        });
    }

    async deleteDocument(id) {
        return this.request(`/api/documents/${id}`, {
            method: 'DELETE',
        });
    }

    // 폴더 구조
    async getFolders() {
        return this.request('/api/folders');
    }

    // 검색
    async searchDocuments(query, folder = null) {
        const params = new URLSearchParams({ q: query });
        if (folder) {
            params.append('folder', folder);
        }
        return this.request(`/api/search?${params.toString()}`);
    }

    // AI 기능 (Phase 3에서 구현 예정)
    async chatWithAI(message) {
        return this.request('/api/llm/chat', {
            method: 'POST',
            body: JSON.stringify({ message }),
        });
    }

    async categorizeDocument(content) {
        return this.request('/api/llm/categorize', {
            method: 'POST',
            body: JSON.stringify({ content }),
        });
    }

    async generateTags(content) {
        return this.request('/api/llm/tag', {
            method: 'POST',
            body: JSON.stringify({ content }),
        });
    }
}

// 전역 API 인스턴스
export const api = new OpenPKBAPI();
export default api;