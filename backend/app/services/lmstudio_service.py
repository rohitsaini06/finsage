from openai import OpenAI
from typing import List, Dict, Optional
from app.config import settings
import json


class LMStudioService:
    def __init__(self):
        # LM Studio provides OpenAI-compatible API
        # Use OpenAI client pointing to LM Studio server
        self.client = OpenAI(
            base_url=settings.LM_STUDIO_BASE_URL,
            api_key="not-needed"  # LM Studio doesn't require API key for local server
        )
        self.model = settings.LM_STUDIO_MODEL
    
    def analyze_document(self, document_text: str, analysis_type: str = "risk") -> Dict:
        """Analyze financial document using LM Studio"""
        
        # Validate document text
        if not document_text or len(document_text.strip()) == 0:
            print("⚠️  Empty document text provided to analyzer")
            return {
                "summary": "No document content provided for analysis",
                "risk_factors": [],
                "confidence": 0.0,
                "error": "Empty document"
            }
        
        # Log document info for debugging
        doc_preview = document_text[:200].replace('\n', ' ') + "..." if len(document_text) > 200 else document_text.replace('\n', ' ')
        print(f"📄 Analyzing document ({len(document_text)} chars, preview: {doc_preview})")
        
        system_prompt = """You are FinSage, an AI financial copilot specialized in financial due diligence. 
        Analyze the provided financial document and extract key insights, risks, and compliance information.
        Provide structured, actionable insights with confidence scores.
        Always respond with valid JSON only, no markdown code blocks."""
        
        user_prompts = {
            "risk": f"""You must analyze the following financial document for risks. The document content is provided below:

=== FINANCIAL DOCUMENT CONTENT START ===
{document_text}
=== FINANCIAL DOCUMENT CONTENT END ===

Based on the document content above, provide a JSON response with:
- summary: Brief risk summary based on the document content
- risk_factors: List of identified risks with severity (low/medium/high/critical), format: [{{"severity": "high", "description": "risk description"}}]
- confidence: Confidence score (0-1)
- flagged_sections: Specific sections that raise concerns

IMPORTANT: The document content is between the START and END markers above. Analyze that content and respond with valid JSON only, no markdown formatting.""",
            
            "compliance": f"""You must analyze the following financial document for compliance issues. The document content is provided below:

=== FINANCIAL DOCUMENT CONTENT START ===
{document_text}
=== FINANCIAL DOCUMENT CONTENT END ===

Based on the document content above, provide a JSON response with:
- summary: Compliance summary based on the document content
- compliance_issues: List of compliance concerns
- standards_checked: List of financial standards referenced
- confidence: Confidence score (0-1)

IMPORTANT: The document content is between the START and END markers above. Analyze that content and respond with valid JSON only, no markdown formatting.""",
            
            "summary": f"""You must summarize the following financial document. The document content is provided below:

=== FINANCIAL DOCUMENT CONTENT START ===
{document_text}
=== FINANCIAL DOCUMENT CONTENT END ===

Based on the document content above, provide a JSON response with:
- executive_summary: High-level summary based on the document content
- key_findings: List of important findings from the document
- financial_metrics: Key financial metrics extracted from the document
- confidence: Confidence score (0-1)

IMPORTANT: The document content is between the START and END markers above. Analyze that content and respond with valid JSON only, no markdown formatting."""
        }
        
        prompt = user_prompts.get(analysis_type, user_prompts["risk"])
        
        # Debug: Verify document text is in prompt
        if document_text not in prompt:
            print(f"⚠️  WARNING: Document text may not be included in prompt!")
            print(f"   Document text length: {len(document_text)}")
            print(f"   Document text in prompt: {'Yes' if document_text[:100] in prompt else 'No'}")
            print(f"   Prompt length: {len(prompt)}")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            print(f"✅ Received response from LM Studio")
            message = response.choices[0].message
            content = message.content
            print(f"📥 Response content length: {len(content)} chars")
            
            # Extract JSON from markdown code blocks if present
            import re
            result = None
            
            # First try: Extract JSON from markdown code blocks
            json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', content, re.DOTALL)
            if json_match:
                try:
                    result = json.loads(json_match.group(1))
                except json.JSONDecodeError:
                    pass
            
            # Second try: Extract JSON object directly from content
            if result is None:
                json_match = re.search(r'\{[\s\S]*"summary"[\s\S]*\}', content)
                if json_match:
                    try:
                        result = json.loads(json_match.group(0))
                    except json.JSONDecodeError:
                        pass
            
            # Third try: Try parsing the entire content as JSON
            if result is None:
                try:
                    result = json.loads(content.strip())
                except json.JSONDecodeError:
                    pass
            
            # Fallback: Create structured response
            if result is None or not isinstance(result, dict):
                result = {
                    "summary": content[:500] if content else "No response generated",
                    "raw_response": content,
                    "confidence": 0.7
                }
            
            return result
            
        except Exception as e:
            error_msg = str(e)
            # Provide more helpful error messages
            if "Connection error" in error_msg or "Connection refused" in error_msg:
                raise Exception(
                    f"LM Studio connection failed. "
                    f"Ensure LM Studio is running at {settings.LM_STUDIO_BASE_URL} "
                    f"with a model loaded. Error: {error_msg}"
                )
            elif "model" in error_msg.lower() and "not found" in error_msg.lower():
                raise Exception(
                    f"Model '{self.model}' not found in LM Studio. "
                    f"Check available models and update LM_STUDIO_MODEL in settings."
                )
            else:
                raise Exception(f"LM Studio API error: {error_msg}")
    
    def query_documents(self, query: str, context: str) -> Dict:
        """Answer query about documents using RAG context"""
        
        system_prompt = """You are FinSage, an AI financial copilot. Answer questions about financial documents 
        using the provided context. Always cite specific sections and provide confidence scores."""
        
        user_prompt = f"""Context from financial documents:
{context}

Question: {query}

Provide a JSON response with:
- answer: Direct answer to the question
- sources: List of relevant document sections cited
- confidence: Confidence score (0-1)
- reasoning: Brief explanation of how you arrived at the answer"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2,
                max_tokens=1500
            )
            
            message = response.choices[0].message
            content = message.content
            
            # Extract JSON from markdown code blocks if present
            import re
            result = None
            
            # First try: Extract JSON from markdown code blocks
            json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', content, re.DOTALL)
            if json_match:
                try:
                    result = json.loads(json_match.group(1))
                except json.JSONDecodeError:
                    pass
            
            # Second try: Extract JSON object directly from content
            if result is None:
                json_match = re.search(r'\{[\s\S]*"answer"[\s\S]*\}', content)
                if json_match:
                    try:
                        result = json.loads(json_match.group(0))
                    except json.JSONDecodeError:
                        pass
            
            # Third try: Try parsing the entire content as JSON
            if result is None:
                try:
                    result = json.loads(content.strip())
                except json.JSONDecodeError:
                    pass
            
            # Fallback: Create structured response
            if result is None or not isinstance(result, dict):
                result = {
                    "answer": content if content else "No response generated",
                    "sources": [],
                    "confidence": 0.7,
                    "reasoning": "Response generated from context"
                }
            
            return result
            
        except Exception as e:
            error_msg = str(e)
            # Provide more helpful error messages
            if "Connection error" in error_msg or "Connection refused" in error_msg:
                raise Exception(
                    f"LM Studio connection failed. "
                    f"Ensure LM Studio is running at {settings.LM_STUDIO_BASE_URL} "
                    f"with a model loaded. Error: {error_msg}"
                )
            else:
                raise Exception(f"LM Studio query error: {error_msg}")

