# PowerMind 300 - Vue前端应用

这是一个为PowerMind 300系统构建的专业Vue多页面网页前端，具有美观的界面和完整的前后端连接功能。

## 功能特性

1. **多页面导航**
   - 首页：系统概览和快速开始
   - 智能对话：与会话级RAG缓存智能Agent进行对话
   - 知识库管理：查看和管理7个专业领域知识库
   - 可视化分析：电力市场价格趋势与成交量分析图表
   - 数据采集：多源数据采集与预处理配置
   - 系统设置：API配置和系统信息

2. **技术栈**
   - Vue 3 (CDN引入)
   - Vue Router 4 (CDN引入)
   - Element Plus UI组件库
   - ECharts 5 图表库
   - Axios HTTP客户端
   - 纯HTML/CSS/JavaScript，无需构建工具

3. **API连接**
   - 完整的API配置模块 (`js/api.js`)
   - 支持模拟数据，当后端不可用时自动降级
   - 可配置的后端API地址 (默认: `http://localhost:8501`)
   - 健康检查机制

## 文件结构

```
vue-frontend/
├── index.html              # 主HTML文件
├── css/
│   └── style.css          # 自定义样式
├── js/
│   ├── app.js             # Vue应用主文件
│   └── api.js             # API连接配置
├── package.json           # 项目配置
├── start.bat              # 启动脚本 (Windows)
├── favicon.ico            # 网站图标
└── README.md              # 本文档
```

## 快速开始

### 方法1：直接打开HTML文件
1. 双击 `vue-frontend/index.html` 文件
2. 在浏览器中打开应用

### 方法2：使用Python HTTP服务器
```bash
# 进入vue-frontend目录
cd vue-frontend

# 启动HTTP服务器 (Python 3)
python -m http.server 8080

# 在浏览器中访问
# http://localhost:8080
```

### 方法3：使用其他HTTP服务器
任何静态文件服务器都可以，例如：
- Node.js: `npx serve`
- PHP: `php -S localhost:8080`
- 或直接使用文件协议打开

## 后端连接配置

前端默认连接到 `http://localhost:8501`，这是Streamlit应用的默认端口。如果需要连接到其他后端：

1. 编辑 `js/api.js` 文件
2. 修改 `BASE_URL` 配置：
```javascript
const API_CONFIG = {
    BASE_URL: 'http://你的后端地址:端口',
    // ...
};
```

## 页面说明

### 1. 首页
- 系统状态概览
- 统计卡片（活跃会话、知识库数量等）
- 快速开始导航

### 2. 智能对话
- 实时聊天界面
- 会话管理（新建、清空）
- 示例查询
- 支持Markdown格式响应

### 3. 知识库管理
- 7个专业领域知识库展示
- 每个知识库的状态和文档数量
- 响应式网格布局

### 4. 可视化分析
- 电力市场价格趋势图（24小时）
- 成交量分析柱状图
- 使用ECharts生成交互式图表

### 5. 数据采集
- 数据源配置表单
- 采集任务管理
- 历史采集结果展示

### 6. 系统设置
- API密钥配置
- 系统信息展示
- 设置保存功能

## 开发说明

### 自定义样式
- 编辑 `css/style.css` 文件
- 使用CSS变量和现代布局技术
- 支持响应式设计

### 添加新页面
1. 在 `js/app.js` 中添加新的页面组件
2. 在路由配置中添加新路由
3. 在导航菜单中添加链接

### API扩展
1. 在 `js/api.js` 的 `API_CONFIG.ENDPOINTS` 中添加新端点
2. 在 `PowerMindAPI` 类中添加对应方法
3. 在页面组件中调用API方法

## 浏览器兼容性

- Chrome 60+
- Firefox 60+
- Safari 12+
- Edge 79+

## 注意事项

1. 由于使用CDN引入依赖，需要网络连接
2. 如果后端API不可用，将自动使用模拟数据
3. 所有数据存储在浏览器本地，刷新页面会重置
4. 建议使用现代浏览器以获得最佳体验

## 联系与支持

如有问题或建议，请联系技术支持：tech@powermind300.com

---
© 2026 PowerMind 300 - 会话级RAG缓存智能Agent系统
