"""
app.py - AI-Powered Data Analysis Tool

A production-ready Flask app that demonstrates AI system thinking:
1. Validates CSV data
2. Intelligently maps columns
3. Builds context-aware prompts
4. Analyzes with Claude
5. Returns structured insights

This is NOT just "upload CSV, ask Claude, return results"
This IS intelligent problem structuring for AI.
"""

from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import csv
import json
import os
from io import StringIO
import anthropic
from datetime import datetime
import re

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = '/tmp'

ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============================================================================
# COMPONENT 1: CSV VALIDATOR
# ============================================================================

class CSVValidator:
    """Validate CSV format, detect data types, flag issues."""
    
    def __init__(self, file_content):
        self.file_content = file_content
        self.errors = []
        self.warnings = []
        self.metadata = {}
    
    def validate(self):
        """Full validation pipeline."""
        try:
            # Parse CSV
            reader = csv.DictReader(StringIO(self.file_content))
            rows = list(reader)
            
            if not rows:
                self.errors.append("CSV is empty")
                return False
            
            if not reader.fieldnames:
                self.errors.append("CSV has no headers")
                return False
            
            # Check for empty columns
            if '' in reader.fieldnames or None in reader.fieldnames:
                self.warnings.append("CSV has unnamed columns")
            
            # Analyze data types and coverage
            self.metadata['row_count'] = len(rows)
            self.metadata['column_count'] = len(reader.fieldnames)
            self.metadata['columns'] = list(reader.fieldnames)
            
            # Detect data types per column
            type_analysis = self._analyze_types(rows, reader.fieldnames)
            self.metadata['type_analysis'] = type_analysis
            
            # Check data quality
            self._check_data_quality(rows, reader.fieldnames)
            
            return len(self.errors) == 0
        
        except Exception as e:
            self.errors.append(f"CSV parsing error: {str(e)}")
            return False
    
    def _analyze_types(self, rows, fieldnames):
        """Detect data types for each column."""
        analysis = {}
        
        for col in fieldnames:
            values = [row.get(col, '').strip() for row in rows if row.get(col)]
            
            if not values:
                analysis[col] = {'type': 'unknown', 'coverage': 0}
                continue
            
            coverage = len(values) / len(rows)
            detected_type = self._detect_type(values)
            
            analysis[col] = {
                'type': detected_type,
                'coverage': round(coverage, 2),
                'sample_values': values[:3]
            }
        
        return analysis
    
    def _detect_type(self, values):
        """Detect type from sample values."""
        if not values:
            return 'unknown'
        
        # Check for numbers
        try:
            int_count = sum(1 for v in values if isinstance(int(v), int))
            if int_count / len(values) > 0.8:
                return 'integer'
        except:
            pass
        
        try:
            float_count = sum(1 for v in values if isinstance(float(v), float))
            if float_count / len(values) > 0.8:
                return 'float'
        except:
            pass
        
        # Check for dates
        date_count = sum(1 for v in values if self._is_date(v))
        if date_count / len(values) > 0.8:
            return 'date'
        
        # Check for boolean
        bool_vals = {'yes', 'no', 'true', 'false', '1', '0', 'y', 'n'}
        bool_count = sum(1 for v in values if v.lower() in bool_vals)
        if bool_count / len(values) > 0.8:
            return 'boolean'
        
        return 'string'
    
    def _is_date(self, value):
        """Check if value looks like a date."""
        date_patterns = [
            r'^\d{4}-\d{2}-\d{2}',
            r'^\d{1,2}/\d{1,2}/\d{2,4}',
            r'^\d{1,2}-\d{1,2}-\d{2,4}'
        ]
        return any(re.match(p, value) for p in date_patterns)
    
    def _check_data_quality(self, rows, fieldnames):
        """Check for data quality issues."""
        for col in fieldnames:
            null_count = sum(1 for row in rows if not row.get(col) or row.get(col).strip() == '')
            null_rate = null_count / len(rows) if rows else 0
            
            if null_rate > 0.5:
                self.warnings.append(f"Column '{col}' is >50% empty")
            elif null_rate > 0.2:
                self.warnings.append(f"Column '{col}' is ~{int(null_rate*100)}% empty")

# ============================================================================
# COMPONENT 2: COLUMN MAPPER
# ============================================================================

class ColumnMapper:
    """Intelligently understand what each column represents."""
    
    def __init__(self, fieldnames, type_analysis):
        self.fieldnames = fieldnames
        self.type_analysis = type_analysis
        self.column_semantics = {}
    
    def map_columns(self):
        """Infer semantic meaning of columns."""
        for col in self.fieldnames:
            semantic = self._infer_semantic(col, self.type_analysis.get(col, {}))
            self.column_semantics[col] = semantic
        
        return self.column_semantics
    
    def _infer_semantic(self, col_name, type_info):
        """Infer what a column represents based on name and type."""
        col_lower = col_name.lower()
        col_type = type_info.get('type', 'string')
        
        # Identifiers
        if any(x in col_lower for x in ['id', 'code', 'key']):
            return {'category': 'identifier', 'importance': 'grouping'}
        
        # Metrics/Numbers
        if col_type in ['integer', 'float']:
            if any(x in col_lower for x in ['revenue', 'sales', 'amount', 'total', 'count']):
                return {'category': 'metric', 'type': 'financial', 'importance': 'high'}
            elif any(x in col_lower for x in ['percentage', 'rate', 'ratio']):
                return {'category': 'metric', 'type': 'ratio', 'importance': 'high'}
            elif any(x in col_lower for x in ['age', 'year', 'duration']):
                return {'category': 'metric', 'type': 'temporal', 'importance': 'medium'}
            else:
                return {'category': 'metric', 'type': 'numeric', 'importance': 'medium'}
        
        # Dates
        if col_type == 'date' or any(x in col_lower for x in ['date', 'time', 'when']):
            return {'category': 'temporal', 'type': 'date', 'importance': 'high'}
        
        # Categories
        if any(x in col_lower for x in ['category', 'type', 'status', 'region', 'sector']):
            return {'category': 'dimension', 'type': 'categorical', 'importance': 'high'}
        
        # Names/Descriptions
        if any(x in col_lower for x in ['name', 'title', 'description', 'notes']):
            return {'category': 'dimension', 'type': 'text', 'importance': 'low'}
        
        # Default
        return {'category': 'unknown', 'importance': 'medium'}

# ============================================================================
# COMPONENT 3: CONTEXT BUILDER
# ============================================================================

class ContextBuilder:
    """Build context for Claude based on data structure."""
    
    def __init__(self, rows, fieldnames, column_semantics):
        self.rows = rows
        self.fieldnames = fieldnames
        self.column_semantics = column_semantics
    
    def build_context(self):
        """Create structured context for AI analysis."""
        context = {
            'summary': self._build_summary(),
            'data_shape': {
                'rows': len(self.rows),
                'columns': len(self.fieldnames)
            },
            'key_columns': self._identify_key_columns(),
            'data_sample': self.rows[:5] if self.rows else [],
            'suggested_analyses': self._suggest_analyses()
        }
        return context
    
    def _build_summary(self):
        """Create natural language summary of the data."""
        metrics = []
        dimensions = []
        temporal = []
        
        for col, semantic in self.column_semantics.items():
            if semantic['category'] == 'metric':
                metrics.append(col)
            elif semantic['category'] == 'dimension':
                dimensions.append(col)
            elif semantic['category'] == 'temporal':
                temporal.append(col)
        
        summary = f"Dataset with {len(self.rows)} records and {len(self.fieldnames)} columns. "
        summary += f"Key metrics: {', '.join(metrics)}. "
        summary += f"Dimensions: {', '.join(dimensions)}. "
        
        if temporal:
            summary += f"Time periods: {', '.join(temporal)}."
        
        return summary
    
    def _identify_key_columns(self):
        """Identify columns most important for analysis."""
        key = []
        
        for col, semantic in self.column_semantics.items():
            if semantic.get('importance') in ['high', 'critical']:
                key.append({'name': col, 'type': semantic['category']})
        
        return key
    
    def _suggest_analyses(self):
        """Suggest analyses based on data structure."""
        suggestions = []
        
        metrics = [col for col, s in self.column_semantics.items() if s['category'] == 'metric']
        dimensions = [col for col, s in self.column_semantics.items() if s['category'] == 'dimension']
        temporal = [col for col, s in self.column_semantics.items() if s['category'] == 'temporal']
        
        if metrics and dimensions:
            suggestions.append(f"Compare {metrics[0]} across {dimensions[0]}")
        
        if metrics and len(metrics) > 1:
            suggestions.append(f"Correlate {metrics[0]} with {metrics[1] if len(metrics) > 1 else 'other metrics'}")
        
        if temporal and metrics:
            suggestions.append(f"Analyze {metrics[0]} trends over {temporal[0]}")
        
        if dimensions:
            suggestions.append(f"Distribution analysis across {dimensions[0]}")
        
        return suggestions

# ============================================================================
# COMPONENT 4: CLAUDE ANALYSIS ENGINE
# ============================================================================

class ClaudeAnalysisEngine:
    """Send context to Claude, get structured analysis."""
    
    def __init__(self, api_key):
        self.client = anthropic.Anthropic(api_key=api_key)
    
    def analyze(self, context, user_question=None):
        """Run analysis with Claude."""
        try:
            # Build prompt
            if user_question:
                prompt = self._build_custom_prompt(context, user_question)
            else:
                prompt = self._build_default_prompt(context)
            
            # Call Claude
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2000,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            result = response.content[0].text
            
            return {
                'status': 'success',
                'analysis': result,
                'tokens_used': response.usage.output_tokens
            }
        
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def _build_default_prompt(self, context):
        """Build default analysis prompt."""
        prompt = f"""
You are a data analyst. Analyze this dataset and provide insights.

Dataset Summary:
{context['summary']}

Data Shape: {context['data_shape']['rows']} rows, {context['data_shape']['columns']} columns

Key Columns:
{json.dumps(context['key_columns'], indent=2)}

Sample Data:
{json.dumps(context['data_sample'], indent=2)}

Suggested Analyses:
{json.dumps(context['suggested_analyses'], indent=2)}

Please provide:
1. Key insights from the data
2. Patterns or anomalies you notice
3. Top 3 recommendations based on the data
4. Confidence level (high/medium/low) for each insight

Format your response as structured analysis with clear sections.
"""
        return prompt
    
    def _build_custom_prompt(self, context, question):
        """Build custom analysis prompt based on user question."""
        prompt = f"""
Dataset Summary:
{context['summary']}

Data Sample:
{json.dumps(context['data_sample'][:3], indent=2)}

User Question: {question}

Analyze the provided dataset in relation to this question.
Provide specific insights, data-driven recommendations, and confidence levels.
"""
        return prompt

# ============================================================================
# FLASK ROUTES
# ============================================================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Main analysis endpoint."""
    
    # Check for file
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Only CSV files allowed'}), 400
    
    try:
        # Read file
        file_content = file.read().decode('utf-8')
        
        # Validate
        validator = CSVValidator(file_content)
        if not validator.validate():
            return jsonify({
                'status': 'validation_error',
                'errors': validator.errors,
                'warnings': validator.warnings
            }), 400
        
        # Parse rows
        reader = csv.DictReader(StringIO(file_content))
        rows = list(reader)
        fieldnames = reader.fieldnames
        
        # Map columns
        mapper = ColumnMapper(fieldnames, validator.metadata['type_analysis'])
        column_semantics = mapper.map_columns()
        
        # Build context
        context_builder = ContextBuilder(rows, fieldnames, column_semantics)
        context = context_builder.build_context()
        
        # Get user question if provided
        user_question = request.form.get('question', None)
        
        # Analyze with Claude
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            return jsonify({'error': 'Claude API key not configured'}), 500
        
        engine = ClaudeAnalysisEngine(api_key)
        analysis = engine.analyze(context, user_question)
        
        return jsonify({
            'status': 'success',
            'validation': {
                'errors': validator.errors,
                'warnings': validator.warnings,
                'metadata': validator.metadata
            },
            'column_semantics': column_semantics,
            'analysis': analysis['analysis'],
            'context_summary': context['summary']
        })
    
    except Exception as e:
        return jsonify({'error': f'Processing error: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
