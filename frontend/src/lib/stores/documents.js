/**
 * 문서 관리 스토어
 * 전역 상태 관리
 */

import { writable, derived } from 'svelte/store';
import { api } from '../api.js';

// 기본 스토어들
export const documents = writable([]);
export const currentDocument = writable(null);
export const folders = writable({});
export const isLoading = writable(false);
export const error = writable(null);

// 검색 관련
export const searchQuery = writable('');
export const searchResults = writable([]);
export const isSearching = writable(false);

// 파생된 스토어들
export const folderTree = derived(folders, ($folders) => {
    // 폴더 구조를 트리 형태로 변환
    const tree = {};
    
    Object.keys($folders).forEach(folderPath => {
        const parts = folderPath.split('/').filter(Boolean);
        let current = tree;
        
        parts.forEach((part, index) => {
            if (!current[part]) {
                current[part] = {
                    name: part,
                    path: parts.slice(0, index + 1).join('/'),
                    count: index === parts.length - 1 ? $folders[folderPath] : 0,
                    children: {}
                };
            }
            current = current[part].children;
        });
    });
    
    return tree;
});

// 문서 액션들
export const documentActions = {
    // 모든 문서 로드
    async loadAll(folder = null) {
        isLoading.set(true);
        error.set(null);
        
        try {
            const docs = await api.getDocuments(folder);
            documents.set(docs);
        } catch (err) {
            error.set(err.message);
            console.error('Failed to load documents:', err);
        } finally {
            isLoading.set(false);
        }
    },

    // 특정 문서 로드
    async loadDocument(id) {
        isLoading.set(true);
        error.set(null);
        
        try {
            const doc = await api.getDocument(id);
            currentDocument.set(doc);
            return doc;
        } catch (err) {
            error.set(err.message);
            console.error('Failed to load document:', err);
            return null;
        } finally {
            isLoading.set(false);
        }
    },

    // 새 문서 생성
    async create(documentData) {
        isLoading.set(true);
        error.set(null);
        
        try {
            const newDoc = await api.createDocument(documentData);
            
            // 문서 목록에 추가
            documents.update(docs => [newDoc, ...docs]);
            currentDocument.set(newDoc);
            
            // 폴더 정보 업데이트
            await documentActions.loadFolders();
            
            return newDoc;
        } catch (err) {
            error.set(err.message);
            console.error('Failed to create document:', err);
            return null;
        } finally {
            isLoading.set(false);
        }
    },

    // 문서 업데이트
    async update(id, updates) {
        isLoading.set(true);
        error.set(null);
        
        try {
            const updatedDoc = await api.updateDocument(id, updates);
            
            // 문서 목록 업데이트
            documents.update(docs => 
                docs.map(doc => doc.id === id ? updatedDoc : doc)
            );
            
            // 현재 문서가 업데이트된 문서라면 갱신
            currentDocument.update(current => 
                current && current.id === id ? updatedDoc : current
            );
            
            return updatedDoc;
        } catch (err) {
            error.set(err.message);
            console.error('Failed to update document:', err);
            return null;
        } finally {
            isLoading.set(false);
        }
    },

    // 문서 삭제
    async delete(id) {
        isLoading.set(true);
        error.set(null);
        
        try {
            await api.deleteDocument(id);
            
            // 문서 목록에서 제거
            documents.update(docs => docs.filter(doc => doc.id !== id));
            
            // 현재 문서가 삭제된 문서라면 초기화
            currentDocument.update(current => 
                current && current.id === id ? null : current
            );
            
            // 폴더 정보 업데이트
            await documentActions.loadFolders();
            
            return true;
        } catch (err) {
            error.set(err.message);
            console.error('Failed to delete document:', err);
            return false;
        } finally {
            isLoading.set(false);
        }
    },

    // 폴더 구조 로드
    async loadFolders() {
        try {
            const response = await api.getFolders();
            folders.set(response.folders);
        } catch (err) {
            console.error('Failed to load folders:', err);
        }
    },

    // 검색
    async search(query, folder = null) {
        if (!query.trim()) {
            searchResults.set([]);
            return;
        }
        
        isSearching.set(true);
        error.set(null);
        
        try {
            const response = await api.searchDocuments(query, folder);
            searchResults.set(response.results);
            searchQuery.set(query);
        } catch (err) {
            error.set(err.message);
            console.error('Search failed:', err);
        } finally {
            isSearching.set(false);
        }
    },

    // 현재 문서 설정
    setCurrent(document) {
        currentDocument.set(document);
    },

    // 에러 초기화
    clearError() {
        error.set(null);
    }
};

// 초기 데이터 로드
documentActions.loadAll();
documentActions.loadFolders();