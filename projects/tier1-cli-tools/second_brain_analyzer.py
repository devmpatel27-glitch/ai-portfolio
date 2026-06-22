"""
second_brain_analyzer.py

Analyze your entire second brain for patterns, gaps, connections.
Uses Ollama for local analysis.

Usage:
    python second_brain_analyzer.py --analyze
    python second_brain_analyzer.py --report
    python second_brain_analyzer.py --suggest-connections
"""

import os
import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime
import argparse

try:
    import requests
except ImportError:
    os.system("pip install requests")
    import requests

# ============================================================================
# CONFIG
# ============================================================================

OLLAMA_API = "http://localhost:11434/api/generate"
KB_DIR = Path.home() / "SecondBrain"

class SecondBrainAnalyzer:
    """Analyze second brain structure and content."""
    
    def __init__(self):
        self.files = []
        self.structure = {}
        self.analysis = {}
        self.model = "llama3.2"
    
    # ========================================================================
    # PHASE 1: SCAN STRUCTURE
    # ========================================================================
    
    def scan_structure(self) -> Dict:
        """Analyze folder structure and files."""
        print("📂 Scanning structure...\n")
        
        structure = defaultdict(lambda: {'files': [], 'size': 0, 'count': 0})
        
        if not KB_DIR.exists():
            print(f"❌ Second brain not found at {KB_DIR}")
            return {}
        
        for md_file in KB_DIR.rglob("*.md"):
            try:
                rel_path = md_file.relative_to(KB_DIR)
                category = str(rel_path.parent)
                
                # Read file
                content = md_file.read_text(encoding='utf-8')
                
                # Extract title
                title = md_file.stem
                if content.startswith('#'):
                    title = content.split('\n')[0].replace('#', '').strip()
                
                file_data = {
                    'name': title,
                    'path': str(rel_path),
                    'size': len(content),
                    'lines': len(content.split('\n')),
                    'links': len([l for l in content.split('\n') if '[[' in l])
                }
                
                structure[category]['files'].append(file_data)
                structure[category]['size'] += len(content)
                structure[category]['count'] += 1
                
                self.files.append(file_data)
            
            except Exception as e:
                print(f"⚠️ Error reading {md_file}: {e}")
        
        self.structure = dict(structure)
        return self.structure
    
    # ========================================================================
    # PHASE 2: ANALYZE CONTENT
    # ========================================================================
    
    def analyze_content(self) -> Dict:
        """Analyze file contents for patterns."""
        print("🔍 Analyzing content...\n")
        
        analysis = {
            'total_files': len(self.files),
            'total_size_kb': sum(f['size'] for f in self.files) / 1024,
            'total_links': sum(f['links'] for f in self.files),
            'avg_file_size': sum(f['size'] for f in self.files) / max(1, len(self.files)),
            'categories': {}
        }
        
        # Per-category analysis
        for category, data in self.structure.items():
            analysis['categories'][category] = {
                'files': data['count'],
                'size_kb': data['size'] / 1024,
                'avg_size': data['size'] / max(1, data['count'])
            }
        
        self.analysis = analysis
        return analysis
    
    # ========================================================================
    # PHASE 3: IDENTIFY GAPS
    # ========================================================================
    
    def identify_gaps(self) -> List[str]:
        """Identify missing content."""
        print("⚠️ Identifying gaps...\n")
        
        gaps = []
        
        # Check for empty categories
        for category, data in self.structure.items():
            if data['count'] == 0:
                gaps.append(f"Empty category: {category}")
        
        # Check for very small files (potential stubs)
        small_files = [f for f in self.files if f['size'] < 200]
        if len(small_files) > len(self.files) * 0.2:
            gaps.append(f"⚠️ {len(small_files)} very small files (potential stubs)")
        
        # Check for files without links
        unlinked = [f for f in self.files if f['links'] == 0]
        if len(unlinked) > len(self.files) * 0.5:
            gaps.append(f"⚠️ {len(unlinked)} files with no backlinks (potential orphans)")
        
        # Check project status
        projects_dir = self.structure.get('02-Projects', {})
        if projects_dir.get('count', 0) == 0:
            gaps.append("No active projects documented")
        
        return gaps
    
    # ========================================================================
    # PHASE 4: SMART SUGGESTIONS (Using Ollama)
    # ========================================================================
    
    def generate_suggestions(self) -> List[str]:
        """Use Ollama to generate smart suggestions."""
        print("💡 Generating suggestions...\n")
        
        suggestions = []
        
        # Build context
        context = self._build_context_summary()
        
        # Check if Ollama is running
        try:
            requests.post(OLLAMA_API, json={'model': self.model, 'prompt': 'test'}, timeout=2)
        except:
            print("⚠️ Ollama not running. Skipping AI suggestions.")
            return suggestions
        
        # Ask Ollama for suggestions
        prompt = f"""Based on this knowledge base structure:

{context}

Provide 3 specific, actionable suggestions to improve this system. Format as:
1. [Title]: [Description]
2. [Title]: [Description]
3. [Title]: [Description]

Keep each under 50 words."""
        
        try:
            response = requests.post(
                OLLAMA_API,
                json={
                    'model': self.model,
                    'prompt': prompt,
                    'stream': False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()['response']
                suggestions = [s.strip() for s in result.split('\n') if s.strip()]
        
        except Exception as e:
            print(f"⚠️ Failed to generate suggestions: {e}")
        
        return suggestions
    
    def _build_context_summary(self) -> str:
        """Build summary for Ollama."""
        summary = f"""
Total Files: {self.analysis['total_files']}
Total Size: {self.analysis['total_size_kb']:.0f} KB
Total Links: {self.analysis['total_links']}

Categories:
"""
        for cat, data in self.analysis.get('categories', {}).items():
            summary += f"  - {cat}: {data['files']} files, {data['size_kb']:.0f} KB\n"
        
        return summary
    
    # ========================================================================
    # PHASE 5: GENERATE REPORT
    # ========================================================================
    
    def generate_report(self) -> str:
        """Generate analysis report."""
        print("📊 Generating report...\n")
        
        report = f"""
{'='*80}
SECOND BRAIN ANALYSIS REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*80}

📈 OVERVIEW
-----------
Total Files: {self.analysis['total_files']}
Total Size: {self.analysis['total_size_kb']:.1f} KB
Average File Size: {self.analysis['avg_file_size']:.0f} bytes
Total Internal Links: {self.analysis['total_links']}

📂 STRUCTURE BREAKDOWN
-----------------------
"""
        
        for cat, data in sorted(self.structure.items()):
            report += f"\n{cat}:"
            report += f"\n  Files: {data['count']}"
            report += f"\n  Size: {data['size']/1024:.1f} KB"
            report += f"\n  Avg Size: {data['size']/max(1, data['count']):.0f} bytes"
            
            # List files
            for f in sorted(data['files'], key=lambda x: x['size'], reverse=True)[:3]:
                report += f"\n    - {f['name']} ({f['size']} bytes)"
        
        # Gaps
        gaps = self.identify_gaps()
        if gaps:
            report += "\n\n⚠️ IDENTIFIED GAPS\n" + "-" * 40 + "\n"
            for gap in gaps:
                report += f"• {gap}\n"
        
        # Suggestions
        suggestions = self.generate_suggestions()
        if suggestions:
            report += "\n\n💡 SUGGESTIONS\n" + "-" * 40 + "\n"
            for i, sugg in enumerate(suggestions, 1):
                report += f"{i}. {sugg}\n"
        
        report += f"\n{'='*80}\n"
        
        return report
    
    # ========================================================================
    # WORKFLOWS
    # ========================================================================
    
    def analyze(self):
        """Full analysis."""
        print("\n🔬 ANALYZING SECOND BRAIN\n")
        
        self.scan_structure()
        self.analyze_content()
        
        report = self.generate_report()
        print(report)
        
        # Save report
        report_file = "brain_analysis_report.txt"
        with open(report_file, 'w') as f:
            f.write(report)
        
        print(f"✅ Report saved to {report_file}\n")

# ============================================================================
# CLI
# ============================================================================

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Second Brain Analyzer')
    parser.add_argument('--analyze', action='store_true', help='Run full analysis')
    
    args = parser.parse_args()
    
    analyzer = SecondBrainAnalyzer()
    
    if args.analyze or len(__import__('sys').argv) == 1:
        analyzer.analyze()
    else:
        parser.print_help()
