import json
import asyncio
from typing import Dict, Any, List, Optional
from src.constants import MAX_OUTPUT_CHARS

class ProcessAnalysisTool:
    """
    Universal business process analysis tool.
    
    Analyzes any business process for:
    - Bottlenecks (slow/blocking steps)
    - Redundancies (repeated work)
    - Dependencies (what blocks what)
    - Data gaps (missing information)
    - Decision points (where errors happen)
    - Improvement opportunities
    
    Works across any industry: wrestling, peptides, SaaS, manufacturing, etc.
    """
    
    async def execute(self, content: str, ctx: dict) -> dict:
        """
        Input: Process description (text format or structured JSON)
        Output: Structured analysis with recommendations
        
        Example input (text):
        '''
        Our wrestling video production: 
        1. Script written (2 hours)
        2. Review script (1 hour) 
        3. Generate video (5-15 min each)
        4. Review video
        5. Post to YouTube
        '''
        
        Example input (JSON):
        {
            "process_name": "Video Production",
            "steps": [
                {"name": "Script", "duration": "2h", "owner": "Dev"},
                {"name": "Review", "duration": "1h", "owner": "Mentor"}
            ]
        }
        """
        
        # Parse input
        raw = (content or "").strip()
        parsed_data = self._parse_input(raw)
        
        if not parsed_data:
            return {
                "error": "process_analysis: provide a process description (text or JSON)",
                "exit_code": 1
            }
        
        # Extract process details
        process = self._extract_process(parsed_data)
        
        if not process.get("steps"):
            return {
                "error": "process_analysis: no steps found in process description",
                "exit_code": 1
            }
        
        # Analyze
        analysis = self._analyze_process(process)
        
        # Format output
        output = self._format_output(analysis)
        
        if len(output) > MAX_OUTPUT_CHARS:
            output = output[:MAX_OUTPUT_CHARS] + "\n\n[...truncated]"
        
        return {
            "output": output,
            "exit_code": 0,
            "analysis": analysis  # Structured data for further processing
        }
    
    def _parse_input(self, raw: str) -> Optional[Dict]:
        """Parse input as JSON or text."""
        if not raw:
            return None
        
        # Try JSON first
        if raw.strip().startswith("{"):
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                pass
        
        # Treat as text description
        return {"description": raw}
    
    def _extract_process(self, data: Dict) -> Dict:
        """Extract structured process from input."""
        process = {
            "name": data.get("process_name") or data.get("name") or "Unnamed Process",
            "description": data.get("description", ""),
            "steps": [],
            "metadata": {}
        }
        
        # If steps already structured, use them
        if "steps" in data and isinstance(data["steps"], list):
            process["steps"] = data["steps"]
        else:
            # Parse from text description
            desc = data.get("description", "")
            if desc:
                process["steps"] = self._parse_steps_from_text(desc)
        
        # Capture metadata
        process["metadata"] = {
            "industry": data.get("industry"),
            "owner": data.get("owner"),
            "frequency": data.get("frequency"),
            "goal": data.get("goal")
        }
        
        return process
    
    def _parse_steps_from_text(self, text: str) -> List[Dict]:
        """Parse steps from text description (numbered lists, bullet points, etc.)"""
        steps = []
        lines = text.strip().split("\n")
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Remove common prefixes
            for prefix in ["- ", "* ", "• "]:
                if line.startswith(prefix):
                    line = line[len(prefix):]
            
            # Remove numbering
            import re
            line = re.sub(r"^\d+[\.\)]\s+", "", line)
            
            if line:
                step = {
                    "id": i + 1,
                    "name": line,
                    "duration": self._extract_duration(line),
                    "owner": self._extract_owner(line),
                    "blockers": [],
                    "risks": []
                }
                steps.append(step)
        
        return steps
    
    def _extract_duration(self, text: str) -> Optional[str]:
        """Extract duration mentions from text."""
        import re
        match = re.search(r"\(([^)]*(?:\d+\s*(?:min|hour|h|day|week)s?)[^)]*)\)", text)
        if match:
            return match.group(1).strip()
        
        # Look for inline mentions
        for pattern in [r"(\d+\s*(?:min|hour|h|day|week)s?)", r"(\d+:?\d*\s*(?:AM|PM|am|pm)?)"]:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return None
    
    def _extract_owner(self, text: str) -> Optional[str]:
        """Extract owner/responsible party."""
        import re
        match = re.search(r"(?:owner|by|assigned to|responsible|lead):\s*(\w+)", text, re.IGNORECASE)
        if match:
            return match.group(1)
        return None
    
    def _analyze_process(self, process: Dict) -> Dict:
        """Analyze process for issues and opportunities."""
        steps = process["steps"]
        
        analysis = {
            "process_name": process["name"],
            "total_steps": len(steps),
            "bottlenecks": [],
            "redundancies": [],
            "dependencies": [],
            "data_gaps": [],
            "decision_points": [],
            "risks": [],
            "opportunities": [],
            "efficiency_score": 0,
            "metrics": {}
        }
        
        # Identify bottlenecks
        analysis["bottlenecks"] = self._find_bottlenecks(steps)
        
        # Identify redundancies
        analysis["redundancies"] = self._find_redundancies(steps)
        
        # Identify dependencies
        analysis["dependencies"] = self._find_dependencies(steps)
        
        # Identify data gaps
        analysis["data_gaps"] = self._find_data_gaps(steps)
        
        # Identify decision points
        analysis["decision_points"] = self._find_decision_points(steps)
        
        # Calculate efficiency score
        analysis["efficiency_score"] = self._calculate_efficiency(analysis, steps)
        
        # Generate opportunities
        analysis["opportunities"] = self._generate_opportunities(analysis)
        
        # Metrics
        analysis["metrics"] = self._calculate_metrics(steps)
        
        return analysis
    
    def _find_bottlenecks(self, steps: List[Dict]) -> List[Dict]:
        """Find slow or blocking steps."""
        bottlenecks = []
        
        for step in steps:
            duration = step.get("duration", "").lower()
            
            # Flag long durations
            if any(x in duration for x in ["day", "week", "month", "long"]):
                bottlenecks.append({
                    "step": step["name"],
                    "reason": f"Long duration: {duration}",
                    "impact": "high",
                    "fix": "Can this be parallelized? Split into smaller tasks? Automate parts?"
                })
            elif any(x in duration for x in ["hour", "hours"]):
                bottlenecks.append({
                    "step": step["name"],
                    "reason": f"Moderate duration: {duration}",
                    "impact": "medium",
                    "fix": "Consider optimization or delegation"
                })
            
            # Flag manual review steps
            if any(x in step["name"].lower() for x in ["review", "approve", "verify", "check", "manual"]):
                bottlenecks.append({
                    "step": step["name"],
                    "reason": "Manual review process (potential bottleneck)",
                    "impact": "medium",
                    "fix": "Automate checks? Create checklist? Use templates?"
                })
        
        return bottlenecks
    
    def _find_redundancies(self, steps: List[Dict]) -> List[Dict]:
        """Find repeated work."""
        redundancies = []
        seen_patterns = {}
        
        for step in steps:
            name_lower = step["name"].lower()
            
            # Group similar steps
            for pattern in ["review", "approve", "check", "validate", "test", "quality"]:
                if pattern in name_lower:
                    key = pattern
                    if key not in seen_patterns:
                        seen_patterns[key] = []
                    seen_patterns[key].append(step["name"])
        
        # Flag multiple occurrences
        for pattern, occurrences in seen_patterns.items():
            if len(occurrences) > 1:
                redundancies.append({
                    "pattern": pattern,
                    "steps": occurrences,
                    "reason": f"{pattern} happens {len(occurrences)} times",
                    "fix": "Can you consolidate these? Combine checks? Batch reviews?"
                })
        
        return redundancies
    
    def _find_dependencies(self, steps: List[Dict]) -> List[Dict]:
        """Find blocking dependencies."""
        dependencies = []
        
        for i, step in enumerate(steps):
            # If step is a review/approval, next step depends on it
            if any(x in step["name"].lower() for x in ["review", "approve", "verify", "sign-off"]):
                if i + 1 < len(steps):
                    dependencies.append({
                        "blocker": step["name"],
                        "blocked": steps[i + 1]["name"],
                        "type": "sequential",
                        "risk": "Delays in blocker cause delays in blocked task"
                    })
        
        return dependencies
    
    def _find_data_gaps(self, steps: List[Dict]) -> List[Dict]:
        """Find missing information or unclear inputs/outputs."""
        data_gaps = []
        
        for step in steps:
            # Steps with unclear inputs/outputs
            if any(x in step["name"].lower() for x in ["tbd", "unclear", "pending", "unknown", "to be"]):
                data_gaps.append({
                    "step": step["name"],
                    "issue": "Unclear requirements or inputs",
                    "fix": "Define inputs, outputs, and acceptance criteria"
                })
            
            # Steps without owner
            if not step.get("owner"):
                data_gaps.append({
                    "step": step["name"],
                    "issue": "No clear owner assigned",
                    "fix": "Assign responsibility to a person/team"
                })
        
        return data_gaps
    
    def _find_decision_points(self, steps: List[Dict]) -> List[Dict]:
        """Find steps where decisions are made (error-prone)."""
        decision_points = []
        
        for step in steps:
            if any(x in step["name"].lower() for x in ["decide", "choose", "evaluate", "assess", "determine"]):
                decision_points.append({
                    "step": step["name"],
                    "risk": "Manual decision point (subjective, error-prone)",
                    "fix": "Create decision criteria, rubric, or automate logic"
                })
        
        return decision_points
    
    def _calculate_efficiency(self, analysis: Dict, steps: List) -> int:
        """Calculate process efficiency score (0-100)."""
        score = 100
        
        # Deductions
        score -= len(analysis["bottlenecks"]) * 5
        score -= len(analysis["redundancies"]) * 8
        score -= len(analysis["data_gaps"]) * 4
        score -= len(analysis["decision_points"]) * 3
        
        return max(0, min(100, score))
    
    def _generate_opportunities(self, analysis: Dict) -> List[Dict]:
        """Generate improvement opportunities."""
        opportunities = []
        
        if analysis["bottlenecks"]:
            opportunities.append({
                "priority": "high",
                "title": "Reduce bottlenecks",
                "description": f"Address {len(analysis['bottlenecks'])} bottleneck(s)",
                "potential_impact": "Could save 30-50% of total process time"
            })
        
        if analysis["redundancies"]:
            opportunities.append({
                "priority": "high",
                "title": "Eliminate redundancies",
                "description": f"Consolidate {len(analysis['redundancies'])} repeated task(s)",
                "potential_impact": "Could reduce steps and improve consistency"
            })
        
        if analysis["data_gaps"]:
            opportunities.append({
                "priority": "medium",
                "title": "Clarify requirements",
                "description": f"Fill {len(analysis['data_gaps'])} data gap(s)",
                "potential_impact": "Reduce rework and errors"
            })
        
        opportunities.append({
            "priority": "medium",
            "title": "Automate manual steps",
            "description": "Identify which steps can be automated or templated",
            "potential_impact": "Free up time for higher-value work"
        })
        
        return opportunities
    
    def _calculate_metrics(self, steps: List) -> Dict:
        """Calculate basic process metrics."""
        return {
            "total_steps": len(steps),
            "parallel_opportunity": "Can any steps run simultaneously?",
            "automation_candidates": self._count_manual_steps(steps),
            "clear_owners": sum(1 for s in steps if s.get("owner"))
        }
    
    def _count_manual_steps(self, steps: List) -> int:
        """Count steps that appear manual/review-based."""
        count = 0
        manual_keywords = ["review", "approve", "check", "verify", "manual", "inspection"]
        for step in steps:
            if any(x in step["name"].lower() for x in manual_keywords):
                count += 1
        return count
    
    def _format_output(self, analysis: Dict) -> str:
        """Format analysis as readable text."""
        lines = []
        
        lines.append(f"# Process Analysis: {analysis['process_name']}")
        lines.append(f"\nTotal Steps: {analysis['total_steps']}")
        lines.append(f"Efficiency Score: {analysis['efficiency_score']}/100")
        
        # Bottlenecks
        if analysis["bottlenecks"]:
            lines.append(f"\n## 🚨 Bottlenecks ({len(analysis['bottlenecks'])})")
            for bn in analysis["bottlenecks"]:
                lines.append(f"\n**{bn['step']}**")
                lines.append(f"- Issue: {bn['reason']}")
                lines.append(f"- Impact: {bn['impact']}")
                lines.append(f"- Fix: {bn['fix']}")
        
        # Redundancies
        if analysis["redundancies"]:
            lines.append(f"\n## ⚠️ Redundancies ({len(analysis['redundancies'])})")
            for red in analysis["redundancies"]:
                lines.append(f"\n**Pattern: {red['pattern']}**")
                lines.append(f"- Occurs in: {', '.join(red['steps'])}")
                lines.append(f"- Fix: {red['fix']}")
        
        # Data Gaps
        if analysis["data_gaps"]:
            lines.append(f"\n## ❓ Data Gaps ({len(analysis['data_gaps'])})")
            for gap in analysis["data_gaps"]:
                lines.append(f"\n**{gap['step']}**")
                lines.append(f"- Issue: {gap['issue']}")
                lines.append(f"- Fix: {gap['fix']}")
        
        # Opportunities
        if analysis["opportunities"]:
            lines.append(f"\n## 💡 Improvement Opportunities")
            for opp in analysis["opportunities"]:
                priority_emoji = "🔴" if opp["priority"] == "high" else "🟡"
                lines.append(f"\n{priority_emoji} **{opp['title']}**")
                lines.append(f"- {opp['description']}")
                lines.append(f"- Impact: {opp['potential_impact']}")
        
        lines.append(f"\n## 📊 Metrics")
        for key, val in analysis["metrics"].items():
            lines.append(f"- {key}: {val}")
        
        return "\n".join(lines)
