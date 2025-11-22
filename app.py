from flask import Flask, render_template, jsonify, request
from transaction_analyzer import transaction_analyzer
from rule_engine import rule_engine
from database import compliance_db

app = Flask(__name__)

@app.route('/')
def index():
    """Compliance dashboard."""
    violations = compliance_db.get_violations(limit=10)
    audit_logs = compliance_db.get_audit_logs(limit=20)
    
    # Calculate compliance score (simplified)
    total_transactions = 100  # Simulated
    violation_count = len(compliance_db.get_violations())
    compliance_score = max(0, 100 - (violation_count * 5))
    
    return render_template('dashboard.html', 
                         violations=violations,
                         audit_logs=audit_logs,
                         compliance_score=compliance_score)

@app.route('/violations')
def violations():
    """Violations page."""
    all_violations = compliance_db.get_violations()
    return render_template('violations.html', violations=all_violations)

@app.route('/api/check_transaction', methods=['POST'])
def check_transaction():
    """Check transaction compliance."""
    try:
        data = request.json
        
        transaction = {
            'account_id': data.get('account_id', 'ACC001'),
            'amount': float(data['amount']),
            'type': data.get('type', 'transfer'),
            'country': data.get('country', 'USA')
        }
        
        # Analyze
        analysis = transaction_analyzer.analyze_transaction(transaction)
        
        # Save
        transaction.update({
            'risk_score': analysis['risk_score'],
            'compliance_status': 'Flagged' if analysis['requires_sar'] else 'Compliant',
            'requires_sar': analysis['requires_sar'],
            'requires_ctr': analysis['requires_ctr']
        })
        
        transaction_id = compliance_db.save_transaction(transaction)
        
        return jsonify({
            'success': True,
            'transaction_id': transaction_id,
            **analysis
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5020)
