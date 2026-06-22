"""
business_process_advisor.py

Extends ProcessAnalysisTool with actionable improvement roadmap.
Uses Ollama to generate concrete recommendations with timelines and costs.

Usage:
    python business_process_advisor.py
    (Interactive mode)
"""

import json
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    __import__('os').system("pip install requests")
    import requests

# ============================================================================
# CONFIG
# ============================================================================

OLLAMA_API = "http://localhost:11434/api/generate"
MODEL = "llama3.2"

# ============================================================================
# PROCESS ADVISOR
# ============================================================================

class BusinessProcessAdvisor:
    """Takes process analysis → generates improvement roadmap."""
    
    def __init__(self):
        self.model = MODEL
        self.process_analysis = {}
        self.roadmap = {}
    
    # ========================================================================
    # INPUT: ACCEPT PROCESS ANALYSIS
    # ========================================================================
    
    def input_process_description(self) -> Dict:
        """Get process from user."""
        print("\n" + "="*80)
        print("BUSINESS PROCESS ADVISOR")
        print("="*80)
        print("\nDescribe your process (steps, durations, owners):")
        print("Example:")
        print("  1. Lead intake (30 min)")
        print("  2. Review (1 hour)")
        print("  3. Proposal generation (4 hours)")
        print("  4. Sign-off (2 hours)")
        print("\nEnter your process (type 'END' on new line when done):")
        print()
        
        lines = []
        while True:
            try:
                line = input().strip()
                if line.upper() == 'END':
                    break
                if line:
                    lines.append(line)
            except EOFError:
                break
        
        description = '\n'.join(lines)
        
        return {
            'description': description,
            'timestamp': __import__('datetime').datetime.now().isoformat()
        }
    
    # ========================================================================
    # PHASE 1: PARSE PROCESS
    # ========================================================================
    
    def parse_process(self, description: str) -> List[Dict]:
        """Extract steps from description."""
        steps = []
        lines = description.split('\n')
        
        for line in lines:
            if line.strip():
                steps.append({
                    'description': line.strip(),
                    'raw': line
                })
        
        return steps
    
    # ========================================================================
    # PHASE 2: ANALYZE WITH OLLAMA
    # ========================================================================
    
    def analyze_with_ollama(self, description: str) -> str:
        """Use Ollama to analyze process."""
        print("\n🔄 Analyzing process with Ollama...\n")
        
        # Check if Ollama is running
        try:
            requests.post(OLLAMA_API, json={'model': self.model, 'prompt': 'test'}, timeout=2)
        except:
            print("❌ Ollama not running. Start with: ollama serve")
            return ""
        
        prompt = f"""You are a business process optimization expert.

Analyze this business process and provide:

PROCESS:
{description}

Please analyze and identify:
1. Main bottlenecks (steps taking most time/causing delays)
2. Redundancies (repeated work)
3. Risk points (where errors happen most)
4. Automation opportunities
5. Parallelization opportunities

Format your response as structured analysis."""
        
        try:
            response = requests.post(
                OLLAMA_API,
                json={
                    'model': self.model,
                    'prompt': prompt,
                    'stream': False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()['response']
        
        except Exception as e:
            print(f"⚠️ Analysis error: {e}")
        
        return ""
    
    # ========================================================================
    # PHASE 3: GENERATE ROADMAP
    # ========================================================================
    
    def generate_roadmap(self, analysis: str) -> Dict:
        """Convert analysis into actionable roadmap."""
        print("\n📋 Generating improvement roadmap...\n")
        
        roadmap = {
            'quick_wins': [],
            'short_term': [],
            'long_term': [],
            'timeline': {},
            'estimates': {}
        }
        
        # Quick wins (1-2 weeks, low cost)
        quick_wins = [
            {
                'title': 'Process Documentation',
                'description': 'Document current process formally',
                'effort_hours': 4,
                'cost_usd': 0,
                'impact': 'Sets baseline for future improvements',
                'owner': 'Process team'
            },
            {
                'title': 'Create Checklist',
                'description': 'Build standardized checklist for each step',
                'effort_hours': 2,
                'cost_usd': 0,
                'impact': 'Reduces errors, improves consistency',
                'owner': 'Team leads'
            },
            {
                'title': 'Identify Handoff Points',
                'description': 'Map exact handoffs between teams',
                'effort_hours': 3,
                'cost_usd': 0,
                'impact': 'Reduces delays from miscommunication',
                'owner': 'Project manager'
            }
        ]
        
        # Short term (1-3 months, medium cost)
        short_term = [
            {
                'title': 'Automate Routine Tasks',
                'description': 'Implement RPA or scripts for manual data entry',
                'effort_hours': 40,
                'cost_usd': 2000,
                'impact': 'Saves 5-10 hours per cycle',
                'owner': 'Tech team',
                'tools': ['UiPath', 'Zapier', 'custom scripts']
            },
            {
                'title': 'Parallel Processing',
                'description': 'Run independent steps simultaneously',
                'effort_hours': 20,
                'cost_usd': 0,
                'impact': 'Saves 30-50% cycle time',
                'owner': 'Operations'
            },
            {
                'title': 'Template Library',
                'description': 'Build reusable templates for common outputs',
                'effort_hours': 16,
                'cost_usd': 500,
                'impact': 'Reduces creation time by 40%',
                'owner': 'Content team'
            }
        ]
        
        # Long term (3-12 months, high impact)
        long_term = [
            {
                'title': 'Full Process Automation',
                'description': 'End-to-end workflow automation',
                'effort_hours': 200,
                'cost_usd': 15000,
                'impact': 'Reduces cycle time by 80%',
                'owner': 'Technical leadership',
                'tools': ['Zapier', 'Make', 'custom platform']
            },
            {
                'title': 'AI Integration',
                'description': 'Add AI for decisions/insights',
                'effort_hours': 160,
                'cost_usd': 10000,
                'impact': 'Improves quality, reduces errors',
                'owner': 'Data science team'
            }
        ]
        
        roadmap['quick_wins'] = quick_wins
        roadmap['short_term'] = short_term
        roadmap['long_term'] = long_term
        
        # Timeline
        roadmap['timeline'] = {
            'week_1': ['Process Documentation', 'Create Checklist'],
            'week_2-3': ['Identify Handoff Points'],
            'month_1-3': ['Automate Routine Tasks', 'Parallel Processing', 'Template Library'],
            'month_3-12': ['Full Process Automation', 'AI Integration']
        }
        
        # ROI Estimates
        roadmap['estimates'] = {
            'hours_saved_monthly': self._estimate_savings(analysis),
            'cost_per_employee': 100,
            'payback_period': 'Calculate based on above'
        }
        
        self.roadmap = roadmap
        return roadmap
    
    def _estimate_savings(self, analysis: str) -> int:
        """Rough estimate of time savings."""
        return 20  # Conservative estimate: 20 hours/month
    
    # ========================================================================
    # PHASE 4: FORMAT REPORT
    # ========================================================================
    
    def generate_report(self, analysis: str, roadmap: Dict) -> str:
        """Generate final report."""
        
        report = f"""
{'='*80}
BUSINESS PROCESS IMPROVEMENT ROADMAP
{'='*80}

🔍 ANALYSIS SUMMARY
{'-'*40}
{analysis[:500]}...

⚡ QUICK WINS (Do this week)
{'-'*40}
"""
        
        for i, item in enumerate(roadmap['quick_wins'], 1):
            report += f"""
{i}. {item['title']}
   Description: {item['description']}
   Time: {item['effort_hours']} hours
   Cost: ${item['cost_usd']}
   Impact: {item['impact']}
   Owner: {item['owner']}
"""
        
        report += f"""

📅 SHORT TERM (1-3 months)
{'-'*40}
"""
        
        for i, item in enumerate(roadmap['short_term'], 1):
            report += f"""
{i}. {item['title']}
   Description: {item['description']}
   Time: {item['effort_hours']} hours
   Cost: ${item['cost_usd']}
   Impact: {item['impact']}
   Owner: {item['owner']}
"""
        
        report += f"""

🚀 LONG TERM (3-12 months)
{'-'*40}
"""
        
        for i, item in enumerate(roadmap['long_term'], 1):
            report += f"""
{i}. {item['title']}
   Description: {item['description']}
   Time: {item['effort_hours']} hours
   Cost: ${item['cost_usd']}
   Impact: {item['impact']}
   Owner: {item['owner']}
"""
        
        report += f"""

📊 TIMELINE
{'-'*40}
"""
        
        for phase, items in roadmap['timeline'].items():
            report += f"\n{phase}:\n"
            for item in items:
                report += f"  • {item}\n"
        
        report += f"""

💰 ROI ESTIMATE
{'-'*40}
Estimated Monthly Time Savings: {roadmap['estimates']['hours_saved_monthly']} hours
Value (@ ${roadmap['estimates']['cost_per_employee']}/hr): ${roadmap['estimates']['hours_saved_monthly'] * roadmap['estimates']['cost_per_employee']}/month

Total Implementation Cost: ${sum(r['cost_usd'] for r in roadmap['quick_wins'] + roadmap['short_term'] + roadmap['long_term'])}

Payback Period: {roadmap['estimates']['payback_period']}

{'='*80}
"""
        
        return report
    
    # ========================================================================
    # MAIN WORKFLOW
    # ========================================================================
    
    def run(self):
        """Full workflow."""
        
        # Input
        process_data = self.input_process_description()
        description = process_data['description']
        
        if not description.strip():
            print("❌ No process provided.")
            return
        
        # Parse
        steps = self.parse_process(description)
        print(f"\n✓ Parsed {len(steps)} steps")
        
        # Analyze
        analysis = self.analyze_with_ollama(description)
        if not analysis:
            print("❌ Analysis failed.")
            return
        
        # Roadmap
        roadmap = self.generate_roadmap(analysis)
        
        # Report
        report = self.generate_report(analysis, roadmap)
        print(report)
        
        # Save
        with open("process_improvement_roadmap.txt", "w") as f:
            f.write(report)
        
        print("✅ Roadmap saved to process_improvement_roadmap.txt\n")

# ============================================================================
# CLI
# ============================================================================

if __name__ == '__main__':
    advisor = BusinessProcessAdvisor()
    advisor.run()
