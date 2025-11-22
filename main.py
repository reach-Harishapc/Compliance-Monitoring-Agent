import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json

from rule_engine import rule_engine
from transaction_analyzer import transaction_analyzer
from violation_detector import violation_detector
from audit_logger import audit_logger
from database import compliance_db

# Load environment variables
load_dotenv("../.env")

# Set Google API key
if not os.environ.get('GOOGLE_API_KEY'):
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

# Initialize Gemini
gemini_llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)

@tool
def check_transaction_compliance(account_id: str, amount: float, transaction_type: str = "transfer",
                                country: str = "USA") -> str:
    """
    Check transaction compliance against AML regulations.
    Args:
        account_id: Account ID
        amount: Transaction amount
        transaction_type: Type (cash, transfer, wire)
        country: Destination country
    Returns:
        JSON compliance check result
    """
    try:
        transaction = {
            'account_id': account_id,
            'amount': amount,
            'type': transaction_type,
            'country': country
        }
        
        # Analyze for AML compliance
        analysis = transaction_analyzer.analyze_transaction(transaction)
        
        # Save transaction
        transaction.update({
            'risk_score': analysis['risk_score'],
            'compliance_status': 'Flagged' if analysis['requires_sar'] else 'Compliant',
            'requires_sar': analysis['requires_sar'],
            'requires_ctr': analysis['requires_ctr']
        })
        
        transaction_id = compliance_db.save_transaction(transaction)
        
        # Create violation if high risk
        if analysis['risk_score'] >= 50:
            violation = violation_detector.detect_violation(
                'AML',
                'AML002',
                f"High-risk transaction detected: ${amount:,.0f}",
                context={'transaction_id': transaction_id, 'risk_factors': analysis['risk_factors']}
            )
            violation['transaction_id'] = transaction_id
            compliance_db.save_violation(violation)
        
        # Log audit event
        log_entry = audit_logger.log_event(
            'Transaction Reviewed',
            f"Reviewed transaction #{transaction_id} for compliance",
            details={'risk_score': analysis['risk_score']}
        )
        compliance_db.save_audit_log(log_entry)
        
        return json.dumps({
            'transaction_id': transaction_id,
            **analysis
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def generate_compliance_report(report_type: str = "Daily Summary") -> str:
    """
    Generate compliance report using Gemini.
    Args:
        report_type: Type of report (Daily Summary, Violation Report, Audit Trail)
    Returns:
        Compliance report
    """
    try:
        # Get recent violations
        violations = compliance_db.get_violations(limit=10)
        
        violation_summary = f"{len(violations)} violations detected" if violations else "No violations"
        
        prompt = f"""Generate a {report_type} compliance report.

Violation Summary: {violation_summary}

Provide:
1. Executive summary
2. Key compliance metrics
3. Action items
4. Regulatory status

Keep it under 150 words and professional."""
        
        report = gemini_llm.invoke(prompt).content
        
        # Log report generation
        log_entry = audit_logger.log_event(
            'Report Generated',
            f"{report_type} compliance report created"
        )
        compliance_db.save_audit_log(log_entry)
        
        return report
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def explain_regulation(regulation_name: str) -> str:
    """
    Explain a specific regulation using Gemini.
    Args:
        regulation_name: Regulation to explain (KYC, AML, GDPR, SOX, PCI-DSS)
    Returns:
        Regulation explanation
    """
    try:
        prompt = f"""Explain the {regulation_name} regulation in banking/finance context.

Provide:
1. What it is
2. Key requirements
3. Why it matters
4. Penalties for non-compliance

Keep it under 120 words and clear."""
        
        explanation = gemini_llm.invoke(prompt).content
        
        return explanation
    except Exception as e:
        return f"Error: {str(e)}"

# Initialize LLM for agent
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)

# Define Tools
tools = [check_transaction_compliance, generate_compliance_report, explain_regulation]

# Define Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a Compliance Monitoring AI Assistant for a financial institution.

Your role is to ensure regulatory compliance and detect violations.

When monitoring compliance:
- Use check_transaction_compliance for transaction reviews
- Use generate_compliance_report for regulatory reporting
- Use explain_regulation for regulation clarification
- Always prioritize regulatory requirements
- Flag suspicious activity immediately
- Maintain comprehensive audit trails

Key Regulations:
- KYC: Know Your Customer
- AML: Anti-Money Laundering
- GDPR: Data Protection
- SOX: Financial Controls
- PCI-DSS: Payment Security

Remember: Compliance violations can result in severe penalties. Be thorough and diligent."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# Create Agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def main():
    """Test the compliance monitoring agent."""
    print("\nCompliance Monitoring Agent")
    print("=" * 50)
    
    test_input = "Check compliance for a $15,000 cash transaction"
    
    print(f"\nUser: {test_input}")
    result = agent_executor.invoke({"input": test_input})
    print(f"\nAgent: {result['output']}")

if __name__ == '__main__':
    main()
