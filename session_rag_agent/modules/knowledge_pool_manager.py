#!/usr/bin/env python3
"""
知识池管理器模块
负责加载和管理所有知识库
"""

import json
from pathlib import Path
from typing import Dict, List, Optional


class KnowledgePoolManager:
    """知识池管理器 - 从外部文件加载知识库"""
    
    def __init__(self, pool_dir: str = "知识池"):
        self.pool_dir = pool_dir
        self.knowledge_bases = {}
        self._load_all_knowledge_bases()
    
    def _load_all_knowledge_bases(self):
        """加载所有知识库"""
        pool_path = Path(self.pool_dir)
        
        if not pool_path.exists():
            print(f"⚠️  知识池目录不存在: {pool_path}")
            return
        
        for json_file in pool_path.glob("*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    kb_data = json.load(f)
                    kb_name = kb_data.get("name")
                    if kb_name:
                        self.knowledge_bases[kb_name] = kb_data
                        print(f"📚 加载知识库: {kb_name} ({len(kb_data.get('documents', []))}条文档)")
            except Exception as e:
                print(f"❌ 加载知识库文件 {json_file} 失败: {e}")
    
    def get_knowledge_base(self, kb_name: str) -> Optional[Dict]:
        """获取指定知识库"""
        return self.knowledge_bases.get(kb_name)
    
    def get_all_kb_names(self) -> List[str]:
        """获取所有知识库名称"""
        return list(self.knowledge_bases.keys())
    
    def get_kb_documents(self, kb_name: str) -> List[str]:
        """获取知识库文档"""
        kb = self.get_knowledge_base(kb_name)
        if kb:
            return kb.get("documents", [])
        return []
    
    def get_kb_description(self, kb_name: str) -> str:
        """获取知识库描述"""
        kb = self.get_knowledge_base(kb_name)
        if kb:
            return kb.get("description", "")
        return ""
    
    def get_kb_tools(self, kb_name: str) -> List[Dict]:
        """获取知识库工具定义"""
        kb = self.get_knowledge_base(kb_name)
        if kb:
            return kb.get("tools", [])
        return []
    
    def list_knowledge_bases(self) -> None:
        """列出所有知识库"""
        kb_names = self.get_all_kb_names()
        print(f"\n📚 可用知识库 ({len(kb_names)}个):")
        for kb_name in kb_names:
            desc = self.get_kb_description(kb_name)
            doc_count = len(self.get_kb_documents(kb_name))
            print(f"  - {kb_name}: {desc} ({doc_count}条文档)")
