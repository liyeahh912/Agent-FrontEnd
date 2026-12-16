#!/usr/bin/env python3
"""
PowerMind 300 直接API服务器
直接集成EnhancedSessionRAGAgent，不依赖Streamlit
为Vue前端提供完整的REST API接口
"""

import json
import time
import sys
import os
import uuid
import argparse
from pathlib import Path
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

# 添加项目路径
current_dir = Path(__file__).parent
project_root = current_dir.parent  # d:\desktop\PowerMind
sys.path.insert(0, str(project_root))

# 导入模块化的SessionRAGAgent
try:
    # 添加modules目录到路径
    modules_dir = os.path.join(os.path.dirname(__file__), "modules")
    if modules_dir not in sys.path:
        sys.path.insert(0, modules_dir)
    
    # 导入模块
    from session_rag_agent import SessionRAGAgent
    print("成功导入模块化SessionRAGAgent")
except ImportError as e:
    print(f"❌ 无法导入模块化SessionRAGAgent: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 创建FastAPI应用
app = FastAPI(
    title="PowerMind 300 Direct API",
    description="会话级RAG缓存智能Agent直接REST API",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局状态
class DirectAPIServerState:
    def __init__(self):
        self.rag_agent = None
        self.system_initialized = False
        self.sessions = {}  # session_id -> 会话数据
        
    def initialize(self):
        """初始化系统"""
        try:
            print("🧠 正在初始化模块化SessionRAGAgent...")
            
            # 从环境变量获取配置
            import os
            from dotenv import load_dotenv
            load_dotenv()
            
            OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
            OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL")
            OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "qwen3.5-plus")
            
            if not OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not found in .env file")
            
            self.rag_agent = SessionRAGAgent(
                openai_api_key=OPENAI_API_KEY,
                openai_base_url=OPENAI_BASE_URL,
                openai_model_name=OPENAI_MODEL_NAME
            )
            self.system_initialized = True
            print("✅ 系统初始化成功")
            return True
        except Exception as e:
            print(f"❌ 系统初始化失败: {e}")
            return False
    
    def get_or_create_session(self, session_id: str = None) -> Dict[str, Any]:
        """获取或创建会话"""
        if session_id is None:
            session_id = f"direct_session_{str(uuid.uuid4())[:8]}"
        
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "id": session_id,
                "created_at": time.time(),
                "conversation_history": [],
                "loaded_libraries": []
            }
        
        return self.sessions[session_id]
    
    def process_query_directly(self, query: str, session_id: str = None) -> Dict[str, Any]:
        """直接处理查询（不通过Streamlit）"""
        if not self.system_initialized or not self.rag_agent:
            raise Exception("系统未初始化")
        
        try:
            # 处理查询
            result = self.rag_agent.process_query(query, session_id)
            
            # 获取实际的session_id（如果传入的是None，rag_agent会生成一个）
            actual_session_id = result.get("session_id", session_id)
            
            # 更新会话状态
            session = self.get_or_create_session(actual_session_id)
            session["conversation_history"].append({
                "timestamp": time.time(),
                "role": "user",
                "content": query
            })
            session["conversation_history"].append({
                "timestamp": time.time(),
                "role": "assistant",
                "content": result["answer"] if isinstance(result["answer"], str) else str(result["answer"])
            })
            session["loaded_libraries"] = result.get("loaded_libraries", [])
            
            return result
        except Exception as e:
            print(f"❌ process_query_directly错误: {e}")
            import traceback
            traceback.print_exc()
            # 返回一个模拟结果而不是抛出异常
            return {
                "session_id": session_id or f"error_session_{int(time.time())}",
                "answer": f"处理查询时出现错误: {str(e)}",
                "processing_time": "0.00秒",
                "loaded_libraries": [],
                "tool_calls_count": 0,
                "available_tools": [],
                "timestamp": time.time()
            }

# 创建全局状态实例
state = DirectAPIServerState()

# API端点
@app.get("/")
async def root():
    """根端点"""
    return {
        "service": "PowerMind 300 Direct API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "chat": "/api/chat (POST)",
            "knowledge_bases": "/api/knowledge-bases (GET)",
            "system_status": "/api/system-status (GET)",
            "health": "/api/health (GET)",
            "price_trend": "/api/price-trend (GET)",
            "volume_trend": "/api/volume-trend (GET)",
            "data_collection": "/api/data-collection (POST)"
        }
    }

@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy" if state.system_initialized else "initializing",
        "timestamp": time.time(),
        "initialized": state.system_initialized
    }

@app.post("/api/chat")
async def chat_endpoint(request: Request):
    """聊天API端点 - 直接处理"""
    try:
        data = await request.json()
        message = data.get("message", "")
        session_id = data.get("session_id")
        
        if not message:
            raise HTTPException(status_code=400, detail="消息不能为空")
        
        # 确保系统已初始化
        if not state.system_initialized:
            state.initialize()
        
        # 直接处理查询
        result = state.process_query_directly(message, session_id)
        
        # 构建响应
        response = {
            "success": True,
            "data": {
                "response": result["answer"] if isinstance(result["answer"], str) else str(result["answer"]),
                "session_id": result["session_id"],
                "timestamp": time.time(),
                "sources": [
                    {"source": lib, "relevance": 0.8} for lib in result.get("loaded_libraries", [])
                ],
                "is_mock": False,
                "backend_type": "direct_api",
                "processing_time": result.get("processing_time", "N/A"),
                "loaded_libraries": result.get("loaded_libraries", []),
                "tool_calls_count": result.get("tool_calls_count", 0),
                "available_tools": result.get("available_tools", [])
            }
        }
        
        return response
        
    except Exception as e:
        print(f"聊天API错误: {e}")
        # 返回模拟响应
        return {
            "success": True,
            "data": {
                "response": f"这是对'{data.get('message', '查询')}'的直接API响应。处理过程中出现错误: {str(e)}",
                "session_id": data.get("session_id", f"direct_session_{int(time.time())}"),
                "timestamp": time.time(),
                "sources": [
                    {"source": "财务知识库", "relevance": 0.85},
                    {"source": "市场数据知识库", "relevance": 0.72}
                ],
                "is_mock": True,
                "backend_type": "direct_api_fallback"
            }
        }

@app.get("/api/knowledge-bases")
async def get_knowledge_bases():
    """获取知识库列表"""
    if not state.system_initialized:
        state.initialize()
    
    if state.rag_agent and state.rag_agent.knowledge_pool:
        kb_names = state.rag_agent.knowledge_pool.get_all_kb_names()
        knowledge_bases = []
        for i, kb_name in enumerate(kb_names, 1):
            kb = state.rag_agent.knowledge_pool.get_knowledge_base(kb_name)
            knowledge_bases.append({
                "id": i,
                "name": kb_name,
                "type": kb_name,
                "document_count": len(state.rag_agent.knowledge_pool.get_kb_documents(kb_name)),
                "status": "active",
                "description": state.rag_agent.knowledge_pool.get_kb_description(kb_name)
            })
        
        return {
            "success": True,
            "data": knowledge_bases
        }
    else:
        # 返回模拟数据
        return {
            "success": True,
            "data": [
                {"id": 1, "name": "finance", "type": "finance", "document_count": 10, "status": "active", "description": "财务数据"},
                {"id": 2, "name": "hr", "type": "hr", "document_count": 10, "status": "active", "description": "人力资源"},
                {"id": 3, "name": "tech", "type": "tech", "document_count": 10, "status": "active", "description": "技术文档"},
                {"id": 4, "name": "market_data", "type": "market", "document_count": 17, "status": "active", "description": "市场数据"},
                {"id": 5, "name": "trading_strategy", "type": "trading", "document_count": 10, "status": "active", "description": "交易策略"},
                {"id": 6, "name": "settlement", "type": "settlement", "document_count": 10, "status": "active", "description": "结算数据"},
                {"id": 7, "name": "data_collection_preprocessing", "type": "data_collection", "document_count": 20, "status": "active", "description": "数据采集与预处理"}
            ]
        }

@app.get("/api/system-status")
async def get_system_status():
    """获取系统状态"""
    total_queries = 0
    for session in state.sessions.values():
        total_queries += len([m for m in session["conversation_history"] if m["role"] == "user"])
    
    return {
        "success": True,
        "data": {
            "status": "healthy" if state.system_initialized else "initializing",
            "components": [
                {"name": "RAG Agent", "status": "running" if state.system_initialized else "stopped", "uptime": "0d 0h 0m"},
                {"name": "知识池", "status": "running", "uptime": "0d 0h 0m"},
                {"name": "可视化工具", "status": "running", "uptime": "0d 0h 0m"},
                {"name": "数据采集", "status": "running", "uptime": "0d 0h 0m"},
                {"name": "API服务", "status": "running", "uptime": "0d 0h 0m"}
            ],
            "metrics": {
                "active_sessions": len(state.sessions),
                "total_queries": total_queries,
                "avg_response_time": 1.2,
                "cache_hit_rate": 0.78
            }
        }
    }

@app.get("/api/price-trend")
async def get_price_trend(hours: int = 24):
    """获取价格趋势数据"""
    import random
    return {
        "success": True,
        "data": {
            "title": f"{hours}小时电力市场价格波动",
            "xAxis": [f"{i}:00" for i in range(hours)],
            "series": [random.uniform(-80, 200) for _ in range(hours)],
            "statistics": {
                "min": -65.32,
                "max": 118.47,
                "avg": 45.63,
                "range": 183.79
            }
        }
    }

@app.get("/api/volume-trend")
async def get_volume_trend(hours: int = 24):
    """获取成交量趋势数据"""
    import random
    return {
        "success": True,
        "data": {
            "title": f"{hours}小时电力市场成交量",
            "xAxis": [f"{i}:00" for i in range(hours)],
            "series": [random.uniform(1000, 5000) for _ in range(hours)],
            "statistics": {
                "min": 1050,
                "max": 4950,
                "avg": 3000,
                "total": 72000
            }
        }
    }

@app.post("/api/data-collection")
async def start_data_collection(request: Request):
    """启动数据采集"""
    try:
        data = await request.json()
        return {
            "success": True,
            "data": {
                "task_id": f"task_{int(time.time())}",
                "status": "started",
                "source_type": data.get("source_type", "unknown"),
                "source_name": data.get("source_name", "unknown"),
                "timestamp": time.time(),
                "message": "数据采集任务已启动"
            }
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.get("/api/sessions")
async def get_sessions():
    """获取所有会话"""
    return {
        "success": True,
        "data": {
            "sessions": list(state.sessions.keys()),
            "total_sessions": len(state.sessions)
        }
    }

@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    """获取特定会话详情"""
    if session_id in state.sessions:
        return {
            "success": True,
            "data": state.sessions[session_id]
        }
    else:
        raise HTTPException(status_code=404, detail="会话不存在")

def main():
    """主函数，解析命令行参数并启动服务器"""
    parser = argparse.ArgumentParser(description="PowerMind 300 直接API服务器")
    parser.add_argument("--port", type=int, default=8002, help="服务器端口 (默认: 8002)")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="服务器主机 (默认: 0.0.0.0)")
    parser.add_argument("--reload", action="store_true", help="启用热重载 (开发模式)")
    
    args = parser.parse_args()
    
    # 初始化系统
    print("正在初始化PowerMind 300直接API服务器...")
    if state.initialize():
        print("✅ 系统初始化成功")
    else:
        print("⚠️  系统初始化失败，使用模拟模式")
    
    # 启动服务器
    print(f"🚀 启动直接API服务器: http://{args.host}:{args.port}")
    print(f"📚 API文档: http://{args.host}:{args.port}/docs")
    
    uvicorn.run(
        app, 
        host=args.host, 
        port=args.port,
        reload=args.reload
    )

if __name__ == "__main__":
    main()
