// Vue 3 应用
const { createApp, ref, onMounted } = Vue;
const { createRouter, createWebHashHistory } = VueRouter;
const { ElMessage, ElMessageBox } = ElementPlus;

// 页面组件
const HomePage = {
    template: `<div class="page-container">
        <div class="page-title"><i class="el-icon-s-home"></i> 系统概览</div>
        <p class="page-subtitle">PowerMind 300 - 会话级RAG缓存智能Agent系统</p>
        <div class="grid-container">
            <div class="card stats-card"><div class="stats-icon"><i class="el-icon-cpu"></i></div><div class="stats-value">3</div><div class="stats-label">活跃会话</div></div>
            <div class="card stats-card"><div class="stats-icon"><i class="el-icon-notebook-2"></i></div><div class="stats-value">7</div><div class="stats-label">知识库</div></div>
            <div class="card stats-card"><div class="stats-icon"><i class="el-icon-chat-line-round"></i></div><div class="stats-value">1245</div><div class="stats-label">总查询数</div></div>
            <div class="card stats-card"><div class="stats-icon"><i class="el-icon-data-analysis"></i></div><div class="stats-value">1.2s</div><div class="stats-label">平均响应时间</div></div>
        </div>
        <div class="card" style="margin-top:30px">
            <div class="card-title"><i class="el-icon-guide"></i> 快速开始</div>
            <div class="grid-container">
                <div class="card knowledge-card" @click="$router.push('/chat')"><div class="kb-icon"><i class="el-icon-chat-line-round"></i></div><div class="kb-name">智能对话</div><div class="kb-desc">与智能Agent进行对话</div></div>
                <div class="card knowledge-card" @click="$router.push('/knowledge')"><div class="kb-icon"><i class="el-icon-notebook-2"></i></div><div class="kb-name">知识库管理</div><div class="kb-desc">查看和管理知识库</div></div>
                <div class="card knowledge-card" @click="$router.push('/visualization')"><div class="kb-icon"><i class="el-icon-data-analysis"></i></div><div class="kb-name">可视化分析</div><div class="kb-desc">查看价格趋势图表</div></div>
                <div class="card knowledge-card" @click="$router.push('/data')"><div class="kb-icon"><i class="el-icon-upload"></i></div><div class="kb-name">数据采集</div><div class="kb-desc">采集和处理数据源</div></div>
            </div>
        </div>
    </div>`
};

const ChatPage = {
    template: `<div class="page-container">
        <div class="page-title"><i class="el-icon-chat-line-round"></i> 智能对话</div>
        <p class="page-subtitle">与会话级RAG缓存智能Agent进行对话</p>
        <div class="chat-container">
            <div class="chat-messages">
                <div v-for="(msg, idx) in messages" :key="idx" class="message" :class="msg.role === 'user' ? 'user-message' : 'assistant-message'">
                    <div class="message-content"><div v-html="formatMessage(msg.content)"></div><div class="message-time">{{ formatTime(msg.timestamp) }}</div></div>
                </div>
                <div v-if="loading" class="message assistant-message"><div class="message-content"><div class="loading-spinner"></div> 智能体正在思考...</div></div>
            </div>
            <div class="chat-input">
                <el-input v-model="userInput" type="textarea" :rows="3" placeholder="输入您的问题..." @keyup.enter.exact="sendMessage" :disabled="loading"></el-input>
                <div style="margin-top:10px">
                    <el-button type="primary" @click="sendMessage" :loading="loading">发送</el-button>
                    <el-button @click="clearChat">清空对话</el-button>
                    <el-tag type="info" style="margin-left:10px">会话ID: {{ sessionId }}</el-tag>
                </div>
            </div>
        </div>
    </div>`,
    setup() {
        const messages = ref([]);
        const userInput = ref('');
        const loading = ref(false);
        const sessionId = ref('session_' + Math.random().toString(36).substr(2, 8));
        
        onMounted(() => {
            messages.value = [{
                role: 'assistant',
                content: '您好！我是PowerMind 300智能助手，基于会话级RAG缓存架构。请问有什么可以帮助您的？',
                timestamp: new Date()
            }];
        });
        
        const formatMessage = (c) => c.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br>');
        const formatTime = (d) => new Date(d).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
        
        const sendMessage = async () => {
            if (!userInput.value.trim() || loading.value) return;
            const userMessage = userInput.value.trim();
            messages.value.push({ role: 'user', content: userMessage, timestamp: new Date() });
            userInput.value = '';
            loading.value = true;
            try {
                // 使用API发送消息
                const response = await window.PowerMindAPI.sendChatMessage(userMessage, sessionId.value);
                
                if (response.success) {
                    messages.value.push({ 
                        role: 'assistant', 
                        content: response.data.response, 
                        timestamp: new Date() 
                    });
                    
                    // 根据响应类型显示不同消息
                    if (response.data.is_mock) {
                        if (response.data.backend_type === 'streamlit') {
                            ElMessage.warning('使用模拟数据 - Streamlit后端缺少REST API');
                        } else {
                            ElMessage.warning('使用模拟数据 - 后端可能未运行');
                        }
                    } else {
                        ElMessage.success('查询处理完成');
                    }
                } else {
                    throw new Error('API返回失败');
                }
            } catch (error) {
                console.error('聊天API错误:', error);
                // 如果API失败，使用本地生成响应
                let response = generateResponse(userMessage);
                messages.value.push({ role: 'assistant', content: response, timestamp: new Date() });
                ElMessage.warning('使用模拟数据，后端API可能未启动');
            } finally { 
                loading.value = false; 
            }
        };
        
        const generateResponse = (q) => {
            if (q.includes('营收') || q.includes('财务')) return `**财务数据查询结果：**\n公司去年第三季度营收：¥1.2亿元，同比增长15%。`;
            if (q.includes('年假') || q.includes('假期')) return `**人力资源政策：**\n员工年假政策：入职满1年5天，满3年10天，满5年15天。`;
            if (q.includes('可视化') || q.includes('图表')) return `**可视化分析结果：**\n已生成电力市场价格趋势图表。最低价格: -65.32元/MWh，最高价格: 118.47元/MWh。`;
            if (q.includes('数据采集')) return `**数据采集完成：**\n从weather_api采集了168条数据，处理时间1.2秒。`;
            return `**智能分析结果：**\n我已分析您的查询"${q}"。系统支持动态知识库加载、会话级缓存、可视化工具和数据采集功能。`;
        };
        
        const clearChat = () => {
            ElMessageBox.confirm('确定要清空当前对话吗？', '提示', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' })
                .then(() => {
                    messages.value = [{ role: 'assistant', content: '对话已清空，请问有什么可以帮助您的？', timestamp: new Date() }];
                    ElMessage.success('对话已清空');
                });
        };
        
        return { messages, userInput, loading, sessionId, formatMessage, formatTime, sendMessage, clearChat };
    }
};

const KnowledgePage = {
    template: `<div class="page-container">
        <div class="page-title"><i class="el-icon-notebook-2"></i> 知识库管理</div>
        <p class="page-subtitle">动态知识库加载 + 会话级缓存架构</p>
        <div class="knowledge-grid">
            <div v-for="kb in knowledgeBases" :key="kb.name" class="card knowledge-card">
                <div class="kb-icon"><i :class="kb.icon"></i></div>
                <div class="kb-name">{{ kb.name }}</div>
                <div class="kb-desc">{{ kb.description }}</div>
                <div class="kb-stats"><span>文档: {{ kb.documents }}</span><el-tag :type="kb.status === '已加载' ? 'success' : 'info'" size="small">{{ kb.status }}</el-tag></div>
            </div>
        </div>
    </div>`,
    setup() {
        const knowledgeBases = ref([
            { name: '财务数据', icon: 'el-icon-money', description: '营收、利润、现金流等财务信息', documents: 45, status: '已加载' },
            { name: '人力资源', icon: 'el-icon-user', description: '年假、绩效、福利等人力资源信息', documents: 32, status: '已加载' },
            { name: '技术文档', icon: 'el-icon-cpu', description: '编程语言、框架、数据库等技术信息', documents: 78, status: '已加载' },
            { name: '市场数据', icon: 'el-icon-data-analysis', description: '电力市场价格、成交量、趋势分析', documents: 120, status: '已加载' },
            { name: '交易策略', icon: 'el-icon-trend-charts', description: '报价策略、报量策略、风险控制', documents: 56, status: '已加载' },
            { name: '结算数据', icon: 'el-icon-document', description: '盈亏计算、绩效分析、风险指标', documents: 67, status: '已加载' },
            { name: '数据采集', icon: 'el-icon-upload', description: '数据采集与预处理模块', documents: 89, status: '已加载' }
        ]);
        return { knowledgeBases };
    }
};

const VisualizationPage = {
    template: `<div class="page-container">
        <div class="page-title"><i class="el-icon-data-analysis"></i> 可视化分析</div>
        <p class="page-subtitle">电力市场价格趋势与成交量分析</p>
        <div class="card"><div class="card-title"><i class="el-icon-trend-charts"></i> 价格趋势图</div><div id="priceChart" class="chart-container"></div></div>
        <div class="card" style="margin-top:20px"><div class="card-title"><i class="el-icon-s-data"></i> 成交量分析</div><div id="volumeChart" class="chart-container"></div></div>
    </div>`,
    setup() {
        onMounted(() => setTimeout(initCharts, 100));
        const initCharts = () => {
            const pc = echarts.init(document.getElementById('priceChart'));
            pc.setOption({ title: { text: '24小时电力市场价格波动', left: 'center' }, tooltip: { trigger: 'axis' },
                xAxis: { type: 'category', data: Array.from({length:24}, (_,i)=>`${i}:00`) },
                yAxis: { type: 'value', name: '价格 (元/MWh)' },
                series: [{ data: Array.from({length:24}, ()=>Math.random()*200-80), type: 'line', smooth: true, lineStyle: { color: '#5470c6', width: 3 }, itemStyle: { color: '#5470c6' } }]
            });
            const vc = echarts.init(document.getElementById('volumeChart'));
            vc.setOption({ title: { text: '24小时电力市场成交量', left: 'center' }, tooltip: { trigger: 'axis' },
                xAxis: { type: 'category', data: Array.from({length:24}, (_,i)=>`${i}:00`) },
                yAxis: { type: 'value', name: '成交量 (MWh)' },
                series: [{ data: Array.from({length:24}, ()=>Math.random()*4000+1000), type: 'bar', itemStyle: { color: '#91cc75' } }]
            });
        };
        return {};
    }
};

const DataPage = {
    template: `<div class="page-container">
        <div class="page-title"><i class="el-icon-upload"></i> 数据采集</div>
        <p class="page-subtitle">多源数据采集与预处理</p>
        <div class="card"><div class="card-title"><i class="el-icon-setting"></i> 数据源配置</div>
            <el-form :model="dataForm" label-width="120px">
                <el-form-item label="数据源类型"><el-select v-model="dataForm.sourceType"><el-option label="网页爬虫" value="web_crawler"></el-option><el-option label="API调用" value="api"></el-option><el-option label="文件上传" value="file"></el-option></el-select></el-form-item>
                <el-form-item label="数据源名称"><el-input v-model="dataForm.sourceName" placeholder="例如: weather_api"></el-input></el-form-item>
                <el-form-item label="时间范围"><el-date-picker v-model="dataForm.dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期"></el-date-picker></el-form-item>
                <el-form-item><el-button type="primary" @click="fetchData">开始采集</el-button><el-button @click="resetForm">重置</el-button></el-form-item>
            </el-form>
        </div>
        <div class="card" style="margin-top:20px"><div class="card-title"><i class="el-icon-document"></i> 采集结果</div>
            <el-table :data="results">
                <el-table-column prop="time" label="时间" width="180"></el-table-column>
                <el-table-column prop="source" label="数据源" width="120"></el-table-column>
                <el-table-column prop="records" label="记录数" width="100"></el-table-column>
                <el-table-column prop="status" label="状态" width="100"><template #default="scope"><el-tag :type="scope.row.status === '成功' ? 'success' : 'danger'">{{ scope.row.status }}</el-tag></template></el-table-column>
                <el-table-column prop="details" label="详情"></el-table-column>
            </el-table>
        </div>
    </div>`,
    setup() {
        const dataForm = ref({ sourceType: 'web_crawler', sourceName: 'weather_api', dateRange: [] });
        const results = ref([
            { time: '2026-03-18 22:30', source: 'weather_api', records: 168, status: '成功', details: '温度、湿度、风速数据采集完成' },
            { time: '2026-03-18 22:25', source: 'power_exchange', records: 24, status: '成功', details: '日前价格数据采集完成' },
            { time: '2026-03-18 22:20', source: 'user_upload', records: 1000, status: '成功', details: 'Excel文件数据标准化完成' }
        ]);
        const fetchData = () => {
            ElMessageBox.confirm('确定开始数据采集吗？', '提示', { confirmButtonText: '确定', cancelButtonText: '取消' }).then(() => {
                results.value.unshift({
                    time: new Date().toLocaleString('zh-CN'),
                    source: dataForm.value.sourceName,
                    records: Math.floor(Math.random()*1000)+100,
                    status: '成功',
                    details: `${dataForm.value.sourceType}数据采集完成，处理时间${(Math.random()*3+0.5).toFixed(1)}秒`
                });
                ElMessage.success('数据采集任务已启动');
            });
        };
        const resetForm = () => { dataForm.value = { sourceType: 'web_crawler', sourceName: 'weather_api', dateRange: [] }; };
        return { dataForm, results, fetchData, resetForm };
    }
};

const SettingsPage = {
    template: `<div class="page-container">
        <div class="page-title"><i class="el-icon-setting"></i> 系统设置</div>
        <p class="page-subtitle">系统配置与API设置</p>
        <div class="card"><div class="card-title"><i class="el-icon-key"></i> API配置</div>
            <el-form :model="settings" label-width="120px">
                <el-form-item label="OpenAI API密钥"><el-input v-model="settings.apiKey" type="password" show-password></el-input></el-form-item>
                <el-form-item label="API地址"><el-input v-model="settings.apiUrl"></el-input></el-form-item>
                <el-form-item label="模型名称"><el-input v-model="settings.modelName"></el-input></el-form-item>
                <el-form-item><el-button type="primary" @click="saveSettings">保存设置</el-button><el-button @click="resetSettings">重置</el-button></el-form-item>
            </el-form>
        </div>
        <div class="card" style="margin-top:20px"><div class="card-title"><i class="el-icon-info"></i> 系统信息</div>
            <el-descriptions :column="2" border>
                <el-descriptions-item label="系统版本">v1.0.0</el-descriptions-item>
                <el-descriptions-item label="构建时间">2026-03-18</el-descriptions-item>
                <el-descriptions-item label="前端框架">Vue 3 + Element Plus</el-descriptions-item>
                <el-descriptions-item label="后端服务">Python Streamlit</el-descriptions-item>
                <el-descriptions-item label="知识库数量">7个</el-descriptions-item>
                <el-descriptions-item label="支持工具">可视化、数据采集等</el-descriptions-item>
            </el-descriptions>
        </div>
    </div>`,
    setup() {
        const settings = ref({
            apiKey: '',
            apiUrl: 'https://dashscope.aliyuncs.com/compatible-mode/v1',
            modelName: 'qwen3.5-plus'
        });
        
        const saveSettings = () => {
            ElMessage.success('设置已保存');
        };
        
        const resetSettings = () => {
            settings.value = {
                apiKey: '',
                apiUrl: 'https://dashscope.aliyuncs.com/compatible-mode/v1',
                modelName: 'qwen3.5-plus'
            };
            ElMessage.info('设置已重置为默认值');
        };
        
        return { settings, saveSettings, resetSettings };
    }
};

// 路由配置
const routes = [
    { path: '/', component: HomePage },
    { path: '/chat', component: ChatPage },
    { path: '/knowledge', component: KnowledgePage },
    { path: '/visualization', component: VisualizationPage },
    { path: '/data', component: DataPage },
    { path: '/settings', component: SettingsPage }
];

// 创建路由
const router = createRouter({
    history: createWebHashHistory(),
    routes
});

// 创建Vue应用
const app = createApp({
    setup() {
        const activeMenu = ref('/');
        const userName = ref('管理员');
        const userAvatar = ref('');
        
        const handleMenuSelect = (index) => {
            activeMenu.value = index;
        };
        
        const handleUserCommand = (command) => {
            if (command === 'logout') {
                ElMessageBox.confirm('确定要退出登录吗？', '提示', {
                    confirmButtonText: '确定',
                    cancelButtonText: '取消',
                    type: 'warning'
                }).then(() => {
                    ElMessage.success('已退出登录');
                });
            } else if (command === 'profile') {
                ElMessage.info('个人资料功能开发中');
            } else if (command === 'settings') {
                router.push('/settings');
            }
        };
        
        // 监听路由变化更新激活菜单
        router.afterEach((to) => {
            activeMenu.value = to.path;
        });
        
        return {
            activeMenu,
            userName,
            userAvatar,
            handleMenuSelect,
            handleUserCommand
        };
    }
});

// 使用Element Plus
app.use(ElementPlus);

// 使用路由
app.use(router);

// 挂载应用
app.mount('#app');

// 全局错误处理
window.addEventListener('error', (event) => {
    console.error('全局错误:', event.error);
});

console.log('PowerMind 300 Vue前端应用已启动');
