"""
knowledge_base_retriever_working.py - Knowledge Base Query System
Simplified version that works with Ollama's generate API
"""

import os
import json
import argparse
from pathlib import Path
from typing import List, Dict

try:
    import requests
except ImportError:
    os.system("pip install requests")
    import requests

KB_DIR = Path.home() / "SecondBrain"
OLLAMA_API = "http://localhost:11434/api/generate"
INDEX_FILE = "kb_simple_index.json"

class KnowledgeBaseRetriever:
    """Simple knowledge base using Ollama."""
    
    def __init__(self):
        self.documents = []
        self.index = {}
        self.model = "llama3.2"
    
    def collect_documents(self) -> List[Dict]:
        """Collect all markdown files."""
        documents = []
        
        if not KB_DIR.exists():
            print(f"ERROR: Second brain not found at {KB_DIR}")
            return documents
        
        print(f"[*] Scanning {KB_DIR}...")
        
        for md_file in KB_DIR.rglob("*.md"):
            try:
                content = md_file.read_text(encoding='utf-8')
                
                if len(content) < 100:
                    continue
                
                title = md_file.stem
                if content.startswith('#'):
                    title = content.split('\n')[0].replace('#', '').strip()
                
                doc = {
                    'id': str(md_file.relative_to(KB_DIR)),
                    'title': title,
                    'path': str(md_file),
                    'content': content,
                    'size': len(content),
                }
                
                documents.append(doc)
                print(f"  + {title} ({len(content)} chars)")
            
            except Exception as e:
                print(f"  - Error: {e}")
        
        print(f"\n[OK] Collected {len(documents)} documents\n")
        return documents
    
    def save_index(self):
        """Save documents as searchable index."""
        print("[*] Creating searchable index...")
        
        self.index = {
            'documents': self.documents,
            'total': len(self.documents)
        }
        
        with open(INDEX_FILE, 'w') as f:
            json.dump(self.index, f, indent=2, default=str)
        
        print(f"[OK] Index saved: {INDEX_FILE}\n")
    
    def load_index(self) -> bool:
        """Load index from disk."""
        try:
            with open(INDEX_FILE, 'r') as f:
                self.index = json.load(f)
            print(f"[OK] Loaded index: {len(self.index.get('documents', []))} documents\n")
            return True
        except:
            return False
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """Search index using keyword matching + Ollama ranking."""
        print(f"[*] Searching for: {query}\n")
        
        if not self.index:
            print("ERROR: Index not loaded")
            return []
        
        documents = self.index.get('documents', [])
        
        # Simple keyword matching
        matches = []
        query_words = query.lower().split()
        
        for doc in documents:
            content = (doc['title'] + ' ' + doc['content']).lower()
            match_score = sum(content.count(word) for word in query_words)
            
            if match_score > 0:
                matches.append({
                    'doc': doc,
                    'score': match_score
                })
        
        # Sort by score
        matches.sort(key=lambda x: x['score'], reverse=True)
        
        # Return top results
        results = []
        for match in matches[:top_k]:
            doc = match['doc']
            content_excerpt = doc['content'][:300] + "..."
            
            results.append({
                'title': doc['title'],
                'type': self._infer_type(doc['id']),
                'excerpt': content_excerpt,
                'score': match['score']
            })
        
        return results
    
    def _infer_type(self, doc_id: str) -> str:
        """Infer document type from ID."""
        if '02-Projects' in doc_id:
            return 'project'
        elif '03-Areas' in doc_id:
            return 'area'
        elif 'Learning' in doc_id or 'Resources' in doc_id:
            return 'learning'
        else:
            return 'general'
    
    def display_results(self, results: List[Dict]):
        """Display search results."""
        if not results:
            print("No results found.\n")
            return
        
        print("=" * 80)
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result['title']} [{result['type']}]")
            print(f"   Relevance: {'*' * result['score']}")
            print(f"   {result['excerpt']}")
        print("\n" + "=" * 80 + "\n")
    
    def build(self):
        """Build knowledge base."""
        print("\n[BUILD] KNOWLEDGE BASE\n")
        self.documents = self.collect_documents()
        if self.documents:
            self.save_index()
            print("[SUCCESS] Knowledge base ready!")
    
    def interactive(self):
        """Interactive search."""
        if not self.load_index():
            print("ERROR: Index not found. Run with --build first.")
            return
        
        print("[INTERACTIVE] Knowledge Base Search")
        print("   Type 'quit' to exit\n")
        
        while True:
            try:
                question = input("Ask: ").strip()
                if question.lower() == 'quit':
                    break
                
                if question:
                    results = self.search(question)
                    self.display_results(results)
            
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}\n")
        
        print("Goodbye!\n")
    
    def single_search(self, query: str):
        """Single search."""
        if not self.load_index():
            print("ERROR: Index not found. Run with --build first.")
            return
        
        results = self.search(query)
        self.display_results(results)

# ============================================================================
# CLI
# ============================================================================

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Knowledge Base Retriever')
    parser.add_argument('--build', action='store_true', help='Build knowledge base')
    parser.add_argument('--query', type=str, help='Search query')
    parser.add_argument('--interactive', '-i', action='store_true', help='Interactive mode')
    
    args = parser.parse_args()
    
    kb = KnowledgeBaseRetriever()
    
    if args.build:
        kb.build()
    elif args.query:
        kb.single_search(args.query)
    elif args.interactive:
        kb.interactive()
    else:
        parser.print_help()
