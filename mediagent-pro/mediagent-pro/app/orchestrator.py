from app.clinical_notes import render_note
from app.policy_agent import search_policies

class AgentOrchestrator:
    def draft_note(self,payload):
        return {"agent":"ClinicalDocumentationAgent",**render_note(payload)}
    def search_policy(self,payload):
        return {"agent":"InsurancePolicyAgent",**search_policies(
            payload["query"],payload["region"],payload["category"],payload["top_k"])}
