# PowerMind 300 - 会话级RAG缓存智能Agent系统

## 🚀 项目简介

PowerMind 300 是一个基于会话级RAG（检索增强生成）缓存技术的智能Agent系统，专为电力市场数据分析与决策支持设计。系统采用模块化架构，提供实时聊天、知识库查询、数据可视化和智能工具调用等功能。

## ✨ 核心特性

- **🧠 智能意图识别**: 自动分析用户查询意图，动态加载相关知识库
- **🔧 模块化架构**: 清晰的模块分离，便于维护和扩展
- **💾 会话级缓存**: 减少重复加载，提高响应速度
- **🛠️ 工具集成**: 支持多种数据处理和可视化工具
- **🌐 前后端分离**: 现代化的Web界面，RESTful API设计
- **📊 多知识库支持**: 财务、HR、市场数据、技术文档等7个专业知识库

## 📁 项目结构

```
PowerMind 1200/
├── session_rag_agent/          # 后端核心模块
│   ├── modules/               # 模块化组件
│   │   ├── intent_detector.py     # 意图检测模块
│   │   ├── expert_llm.py          # 专家LLM模块
│   │   ├── knowledge_pool_manager.py # 知识库管理
│   │   ├── tool_manager.py        # 工具管理
│   │   ├── visualization_tools.py # 可视化工具
│   │   ├── data_collection_tools.py # 数据采集工具
│   │   └── session_rag_agent.py   # 主Agent类
│   ├── 知识池/                 # 知识库JSON文件
│   ├── 工具池/                 # 工具定义文件
│   ├── direct_api_server.py   # FastAPI服务器
│   └── main.py               # 命令行测试入口
├── vue-frontend/              # 前端界面
│   ├── index.html            # 主页面
│   ├── js/                   # JavaScript文件
│   │   ├── api.js            # API连接配置
│   │   └── app.js            # 前端应用逻辑
│   └── css/                  # 样式文件
├── 启动PowerMind.bat          # 一键启动脚本
├── 系统框架介绍.md            # 系统架构文档
├── README.md                 # 本文件
└── .env                      # 环境变量配置
```

## 🚦 快速开始

### 环境要求

- Python 3.8+
- Node.js (可选，用于前端开发)
- OpenAI API密钥

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <项目地址>
   cd PowerMind 1200
   ```

2. **安装Python依赖**
   ```bash
   cd session_rag_agent
   pip install -r requirements.txt
   ```

3. **配置环境变量**
   复制 `.env.example` 为 `.env` 并填写您的OpenAI API密钥：
   ```
   OPENAI_API_KEY=your_api_key_here
   OPENAI_BASE_URL=https://api.openai.com/v1
   OPENAI_MODEL_NAME=qwen3.5-plus
   ```

### 启动系统

#### 方法一：使用一键启动脚本（推荐）
```bash
双击运行 "启动PowerMind.bat"
```
脚本会自动：
1. 检查Python环境
2. 启动后端API服务器（端口8003）
3. 启动前端HTTP服务器（端口8080）
4. 打开浏览器访问前端界面

#### 方法二：手动启动
1. **启动后端API服务器**：
   ```bash
   cd session_rag_agent
   python direct_api_server.py --port 8003
   ```

2. **启动前端HTTP服务器**（新终端）：
   ```bash
   cd vue-frontend
   python -m http.server 8080
   ```

3. **访问系统**：
   - 前端界面：http://localhost:8080
   - API文档：http://localhost:8003/docs

## 📖 使用指南

### 1. 基本使用
1. 打开浏览器访问 http://localhost:8080
2. 在聊天框中输入问题，如："公司年假政策是什么？"
3. 系统会自动识别意图，查询相关知识库，并返回详细回答

### 2. 可用功能
- **实时聊天**: 与智能Agent对话
- **知识库查询**: 访问7个专业知识库
- **数据可视化**: 查看价格趋势、成交量图表
- **系统监控**: 查看服务状态和运行指标
- **数据采集**: 启动数据采集任务

### 3. API使用
系统提供完整的REST API：
- `POST /api/chat` - 发送聊天消息
- `GET /api/knowledge-bases` - 获取知识库列表
- `GET /api/price-trend` - 获取价格趋势数据
- `GET /api/system-status` - 获取系统状态
- `GET /api/health` - 健康检查

详细API文档：http://localhost:8003/docs

## 🧩 模块说明

### 核心模块
1. **IntentDetector** - 意图检测模块
   - 使用LLM分析用户查询意图
   - 返回需要激活的知识库列表

2. **ExpertLLM** - 专家LLM模块
   - 处理具体业务逻辑
   - 支持工具调用和知识库查询

3. **KnowledgePoolManager** - 知识库管理
   - 管理多个JSON知识库
   - 提供智能检索功能

4. **ToolManager** - 工具管理
   - 注册和管理各种工具函数
   - 支持动态工具调用

5. **SessionRAGAgent** - 主Agent类
   - 整合所有模块功能
   - 提供统一的处理接口

### 知识库
系统包含7个预设知识库：
1. **finance** - 财务数据和分析
2. **hr** - 人力资源政策和流程
3. **market_data** - 电力市场数据
4. **tech** - 技术文档和指南
5. **trading_strategy** - 交易策略和方法
6. **settlement** - 结算和清算流程
7. **data_collection_preprocessing** - 数据采集与预处理

### 工具池
包含多种实用工具：
- 数据可视化工具（价格趋势、成交量分析）
- 数据采集工具（API调用、文件处理）
- 数据库操作工具
- 报告生成工具

## 🔧 开发指南

### 添加新的知识库
1. 在 `session_rag_agent/知识池/` 目录下创建新的JSON文件
2. 文件格式参考现有的知识库文件
3. 系统会自动加载新的知识库

### 添加新的工具
1. 在 `session_rag_agent/工具池/` 目录下创建Python文件
2. 定义工具函数并使用 `@tool` 装饰器注册
3. 系统启动时会自动加载新工具

### 修改API配置
- 后端端口：修改 `direct_api_server.py` 启动参数
- 前端API地址：修改 `vue-frontend/js/api.js` 中的 `BASE_URL`
- 环境变量：编辑 `.env` 文件

## 🐛 故障排除

### 常见问题

1. **Python依赖安装失败**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

2. **端口被占用**
   ```bash
   # 修改启动端口
   python direct_api_server.py --port 8004
   ```

3. **OpenAI API连接失败**
   - 检查 `.env` 文件中的API密钥
   - 确认网络连接正常
   - 检查API配额是否充足

4. **前端无法连接后端**
   - 检查 `vue-frontend/js/api.js` 中的 `BASE_URL`
   - 确认后端服务器正在运行
   - 检查防火墙设置

### 日志查看
- 后端日志：查看启动的CMD窗口输出
- 前端日志：浏览器开发者工具控制台
- API日志：访问 http://localhost:8003/docs 测试接口

## 📈 性能优化

### 缓存策略
- 会话级知识库缓存，减少重复加载
- 查询结果缓存，提高重复查询速度
- 工具调用结果缓存，避免重复计算

### 并发处理
- 支持多个会话同时处理
- 异步API设计，提高吞吐量
- 连接池管理，优化资源使用

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 📞 支持与联系

如有问题或建议，请：
1. 查看 [系统框架介绍.md](系统框架介绍.md) 了解详细架构
2. 查看 [RAG库和工具添加指南.md](RAG库和工具添加指南.md) 了解扩展方法
3. 提交 Issue 或 Pull Request

## 🙏 致谢

感谢所有为项目做出贡献的开发者！

---
**PowerMind 300** - 智能决策，电力未来 ⚡
