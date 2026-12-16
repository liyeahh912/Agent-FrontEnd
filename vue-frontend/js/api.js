// PowerMind 300 API 连接配置
const API_CONFIG = {
    // 后端API基础URL - 使用直接API服务器（端口8003）
    BASE_URL: 'http://localhost:8003',
    
    // API端点
    ENDPOINTS: {
        // 对话API
        CHAT: '/api/chat',
        
        // 知识库API
        KNOWLEDGE_BASES: '/api/knowledge-bases',
        KNOWLEDGE_DOCUMENTS: '/api/knowledge-documents',
        
        // 可视化API
        VISUALIZATION: '/api/visualization',
        PRICE_TREND: '/api/price-trend',
        VOLUME_TREND: '/api/volume-trend',
        
        // 数据采集API
        DATA_COLLECTION: '/api/data-collection',
        DATA_SOURCES: '/api/data-sources',
        
        // 系统API
        SYSTEM_STATUS: '/api/system-status',
        HEALTH_CHECK: '/api/health'
    },
    
    // 默认请求配置
    DEFAULT_HEADERS: {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    },
    
    // 超时设置（毫秒）
    TIMEOUT: 30000
};

// API服务类
class PowerMindAPI {
    constructor() {
        this.baseUrl = API_CONFIG.BASE_URL;
        this.headers = API_CONFIG.DEFAULT_HEADERS;
    }
    
    // 通用请求方法
    async request(endpoint, method = 'GET', data = null) {
        const url = `${this.baseUrl}${endpoint}`;
        const options = {
            method,
            headers: this.headers,
            timeout: API_CONFIG.TIMEOUT
        };
        
        if (data && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
            options.body = JSON.stringify(data);
        }
        
        try {
            const response = await fetch(url, options);
            
            if (!response.ok) {
                // 如果是403错误，说明后端是Streamlit应用，不是REST API
                if (response.status === 403 || response.status === 404) {
                    console.warn(`后端端点 ${endpoint} 不存在，使用模拟数据。后端可能是Streamlit Web应用。`);
                    return this.getMockData(endpoint, data, true);
                }
                throw new Error(`API请求失败: ${response.status} ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API请求错误:', error);
            
            // 返回模拟数据用于演示
            return this.getMockData(endpoint, data, false);
        }
    }
    
    // 获取模拟数据（当后端不可用时）
    getMockData(endpoint, data, isStreamlitBackend = false) {
        console.log('使用模拟数据，端点:', endpoint);
        
        if (endpoint === API_CONFIG.ENDPOINTS.CHAT) {
            let responseMessage;
            if (isStreamlitBackend) {
                responseMessage = `这是对"${data?.message || '查询'}"的模拟响应。检测到Streamlit后端正在运行，但缺少REST API端点。\n\n**建议:**\n1. 直接访问 http://localhost:8501 使用Streamlit完整界面\n2. 或为Streamlit应用添加REST API支持`;
            } else {
                responseMessage = `这是对"${data?.message || '查询'}"的模拟响应。后端服务当前不可用，请确保Streamlit应用正在运行。`;
            }
            
            return {
                success: true,
                data: {
                    response: responseMessage,
                    session_id: data?.session_id || 'mock_session_' + Date.now(),
                    timestamp: new Date().toISOString(),
                    sources: [
                        { source: '财务知识库', relevance: 0.85 },
                        { source: '市场数据知识库', relevance: 0.72 }
                    ],
                    is_mock: true,
                    backend_type: isStreamlitBackend ? 'streamlit' : 'none'
                }
            };
        }
        
        if (endpoint === API_CONFIG.ENDPOINTS.KNOWLEDGE_BASES) {
            return {
                success: true,
                data: [
                    { id: 1, name: '财务数据', type: 'finance', document_count: 45, status: 'active' },
                    { id: 2, name: '人力资源', type: 'hr', document_count: 32, status: 'active' },
                    { id: 3, name: '技术文档', type: 'tech', document_count: 78, status: 'active' },
                    { id: 4, name: '市场数据', type: 'market', document_count: 120, status: 'active' },
                    { id: 5, name: '交易策略', type: 'trading', document_count: 56, status: 'active' },
                    { id: 6, name: '结算数据', type: 'settlement', document_count: 67, status: 'active' },
                    { id: 7, name: '数据采集', type: 'data_collection', document_count: 89, status: 'active' }
                ]
            };
        }
        
        if (endpoint === API_CONFIG.ENDPOINTS.PRICE_TREND) {
            return {
                success: true,
                data: {
                    title: '24小时电力市场价格波动',
                    xAxis: Array.from({length: 24}, (_, i) => `${i}:00`),
                    series: Array.from({length: 24}, () => Math.random() * 200 - 80),
                    statistics: {
                        min: -65.32,
                        max: 118.47,
                        avg: 45.63,
                        range: 183.79
                    }
                }
            };
        }
        
        if (endpoint === API_CONFIG.ENDPOINTS.VOLUME_TREND) {
            return {
                success: true,
                data: {
                    title: '24小时电力市场成交量',
                    xAxis: Array.from({length: 24}, (_, i) => `${i}:00`),
                    series: Array.from({length: 24}, () => Math.random() * 4000 + 1000),
                    statistics: {
                        min: 1050,
                        max: 4950,
                        avg: 3000,
                        total: 72000
                    }
                }
            };
        }
        
        if (endpoint === API_CONFIG.ENDPOINTS.SYSTEM_STATUS) {
            return {
                success: true,
                data: {
                    status: 'healthy',
                    components: [
                        { name: 'RAG Agent', status: 'running', uptime: '5d 3h 12m' },
                        { name: '知识池', status: 'running', uptime: '5d 3h 10m' },
                        { name: '可视化工具', status: 'running', uptime: '5d 2h 45m' },
                        { name: '数据采集', status: 'running', uptime: '5d 2h 30m' },
                        { name: 'API服务', status: 'running', uptime: '5d 3h 0m' }
                    ],
                    metrics: {
                        active_sessions: 3,
                        total_queries: 1245,
                        avg_response_time: 1.2,
                        cache_hit_rate: 0.78
                    }
                }
            };
        }
        
        // 默认响应
        return {
            success: true,
            data: { message: '模拟API响应', endpoint, timestamp: new Date().toISOString() }
        };
    }
    
    // 聊天API
    async sendChatMessage(message, sessionId = null) {
        const data = {
            message,
            session_id: sessionId || `session_${Date.now()}`,
            timestamp: new Date().toISOString()
        };
        
        return this.request(API_CONFIG.ENDPOINTS.CHAT, 'POST', data);
    }
    
    // 获取知识库列表
    async getKnowledgeBases() {
        return this.request(API_CONFIG.ENDPOINTS.KNOWLEDGE_BASES);
    }
    
    // 获取价格趋势数据
    async getPriceTrend(hours = 24) {
        return this.request(`${API_CONFIG.ENDPOINTS.PRICE_TREND}?hours=${hours}`);
    }
    
    // 获取成交量趋势数据
    async getVolumeTrend(hours = 24) {
        return this.request(`${API_CONFIG.ENDPOINTS.VOLUME_TREND}?hours=${hours}`);
    }
    
    // 获取系统状态
    async getSystemStatus() {
        return this.request(API_CONFIG.ENDPOINTS.SYSTEM_STATUS);
    }
    
    // 启动数据采集任务
    async startDataCollection(sourceType, sourceName, dateRange) {
        const data = {
            source_type: sourceType,
            source_name: sourceName,
            date_range: dateRange,
            timestamp: new Date().toISOString()
        };
        
        return this.request(API_CONFIG.ENDPOINTS.DATA_COLLECTION, 'POST', data);
    }
    
    // 健康检查
    async healthCheck() {
        try {
            const response = await fetch(`${this.baseUrl}${API_CONFIG.ENDPOINTS.HEALTH_CHECK}`, {
                method: 'GET',
                timeout: 5000
            });
            return response.ok;
        } catch (error) {
            return false;
        }
    }
}

// 创建全局API实例
const api = new PowerMindAPI();

// 导出API实例和配置
window.PowerMindAPI = api;
window.API_CONFIG = API_CONFIG;

console.log('PowerMind 300 API模块已加载');
