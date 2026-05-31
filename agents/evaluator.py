"""Evaluation Agent with multi-agent consensus logic."""

import math
import os

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from openai import OpenAI

from prompts.agent_prompts import EVALUATION_PROMPT


class EvaluatorAgent:
    """Agent for evaluating and building consensus from all findings."""

    EMBEDDING_MODEL = "text-embedding-3-small"
    SIMILARITY_THRESHOLD = 0.85
    SEVERITY_ORDER = {"Low": 1, "Medium": 2, "High": 3}
    CONFIDENCE_LEVELS = {1: "Low", 2: "Medium", 3: "High"}

    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0,
            openai_api_key=api_key
        )
        self.embedding_client = OpenAI(api_key=api_key)
        self._embedding_cache = {}

    def evaluate(self, bug_findings: list, optimization_findings: list,
                 standards_findings: list, rule_issues: list) -> dict:
        """
        Evaluate all findings and build consensus.

        Args:
            bug_findings: Findings from bug detector
            optimization_findings: Findings from optimizer
            standards_findings: Findings from standards checker
            rule_issues: Issues from rule-based checks

        Returns:
            Final evaluation report with confidence scores
        """
        # Combine all findings
        all_findings = (
            bug_findings + optimization_findings +
            standards_findings + rule_issues
        )

        if not all_findings:
            return {
                'total_issues': 0,
                'severity_counts': {'High': 0, 'Medium': 0, 'Low': 0},
                'confidence_scores': {},
                'quality_score': 100,
                'summary': 'No issues found. Code is in excellent condition!'
            }

        # Multi-agent consensus logic
        consensus_findings = self._build_consensus(all_findings)

        # Calculate severity counts
        severity_counts = self._count_by_severity(consensus_findings)

        # Calculate quality score
        quality_score = self._calculate_quality_score(severity_counts, len(all_findings))

        # Get LLM evaluation
        llm_summary = self._get_llm_evaluation(consensus_findings)

        return {
            'total_issues': len(consensus_findings),
            'severity_counts': severity_counts,
            'confidence_scores': {f['issue'][:50]: f['confidence'] for f in consensus_findings},
            'quality_score': quality_score,
            'summary': llm_summary,
            'findings': consensus_findings
        }

    def get_embedding(self, text: str) -> list:
        """Get cached embedding for a finding description."""
        normalized_text = (text or "").strip()
        if not normalized_text:
            raise ValueError("Cannot generate embedding for empty text.")

        if normalized_text in self._embedding_cache:
            return self._embedding_cache[normalized_text]

        response = self.embedding_client.embeddings.create(
            model=self.EMBEDDING_MODEL,
            input=normalized_text
        )
        embedding = response.data[0].embedding
        self._embedding_cache[normalized_text] = embedding
        return embedding

    def cosine_similarity(self, vec1: list, vec2: list) -> float:
        """Compute cosine similarity between two vectors."""
        if not vec1 or not vec2 or len(vec1) != len(vec2):
            return 0.0

        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(value * value for value in vec1))
        norm2 = math.sqrt(sum(value * value for value in vec2))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    def _build_consensus(self, findings: list) -> list:
        """
        Build semantic consensus across findings using embeddings and cosine similarity.
        Falls back to exact line/type grouping when embedding generation fails.
        """
        clusters = self._cluster_findings_semantically(findings)
        consensus_findings = []

        for cluster in clusters:
            merged = self._merge_finding_cluster(cluster)
            consensus_findings.append(merged)

        return consensus_findings

    def _cluster_findings_semantically(self, findings: list) -> list:
        """Group findings by semantic similarity while preserving finding compatibility."""
        prepared_findings = []
        for finding in findings:
            finding_copy = finding.copy()
            finding_copy['_semantic_text'] = self._build_semantic_text(finding_copy)
            finding_copy['_embedding'] = self._safe_get_embedding(finding_copy['_semantic_text'])
            prepared_findings.append(finding_copy)

        clusters = []
        for finding in prepared_findings:
            matched_cluster = None
            best_similarity = 0.0

            for cluster in clusters:
                similarity = self._get_cluster_similarity(finding, cluster)
                if similarity >= self.SIMILARITY_THRESHOLD and similarity > best_similarity:
                    matched_cluster = cluster
                    best_similarity = similarity

            if matched_cluster is None:
                clusters.append([finding])
            else:
                matched_cluster.append(finding)

        return clusters

    def _get_cluster_similarity(self, finding: dict, cluster: list) -> float:
        """Return the best semantic similarity score between a finding and cluster members."""
        similarities = []

        for cluster_finding in cluster:
            if not self._findings_are_compatible(finding, cluster_finding):
                continue

            current_embedding = finding.get('_embedding')
            cluster_embedding = cluster_finding.get('_embedding')

            if current_embedding and cluster_embedding:
                similarities.append(self.cosine_similarity(current_embedding, cluster_embedding))
            elif self._fallback_match(finding, cluster_finding):
                similarities.append(1.0)

        if not similarities:
            return 0.0

        return max(similarities)

    def _fallback_match(self, finding: dict, other_finding: dict) -> bool:
        """Fallback duplicate detection when embeddings are unavailable."""
        same_line = finding.get('line', 0) == other_finding.get('line', 0)
        same_type = finding.get('type', 'unknown') == other_finding.get('type', 'unknown')
        same_issue = finding.get('issue', '').strip().lower() == other_finding.get('issue', '').strip().lower()
        return same_issue or (same_line and same_type)

    def _findings_are_compatible(self, finding: dict, other_finding: dict) -> bool:
        """Guard against merging unrelated categories of findings."""
        return (
            self._lines_are_compatible(finding.get('line'), other_finding.get('line'))
            and self._types_are_compatible(finding.get('type'), other_finding.get('type'))
        )

    def _lines_are_compatible(self, line_a, line_b) -> bool:
        """Allow semantic grouping for exact, nearby, or missing line references."""
        if line_a is None or line_b is None:
            return True
        return abs(line_a - line_b) <= 2

    def _types_are_compatible(self, type_a, type_b) -> bool:
        """Allow same-type matches or broad issue categories when type is missing."""
        if not type_a or not type_b:
            return True
        return type_a == type_b

    def _build_semantic_text(self, finding: dict) -> str:
        """Build normalized text used for semantic matching."""
        issue = finding.get('issue', 'Issue')
        finding_type = finding.get('type', 'unknown')
        return f"{finding_type}: {issue}".strip()

    def _safe_get_embedding(self, text: str):
        """Get embedding with error handling."""
        try:
            return self.get_embedding(text)
        except Exception:
            return None

    def _merge_finding_cluster(self, cluster: list) -> dict:
        """Merge a cluster of semantically similar findings into one consensus issue."""
        base_finding = cluster[0].copy()
        agents = []
        severities = []

        for finding in cluster:
            agent = finding.get('agent', 'RuleBasedChecker')
            if agent not in agents:
                agents.append(agent)
            severities.append(finding.get('severity', 'Low'))

        base_finding['issue'] = self._select_representative_issue(cluster)
        base_finding['severity'] = self._upgrade_severity(severities, len(agents))
        base_finding['confidence'] = self._calculate_confidence(len(agents))
        base_finding['detected_by'] = agents

        if cluster:
            line_values = [finding.get('line') for finding in cluster if finding.get('line') is not None]
            if line_values:
                base_finding['line'] = min(line_values)

        base_finding.pop('_embedding', None)
        base_finding.pop('_semantic_text', None)
        return base_finding

    def _select_representative_issue(self, cluster: list) -> str:
        """Choose the most descriptive issue text from a cluster."""
        sorted_cluster = sorted(
            cluster,
            key=lambda finding: len((finding.get('issue') or '').strip()),
            reverse=True
        )
        return sorted_cluster[0].get('issue', 'Issue')

    def _upgrade_severity(self, severities: list, agreement_count: int) -> str:
        """Use the highest reported severity, then upgrade on multi-agent agreement."""
        highest_level = max(self.SEVERITY_ORDER.get(severity, 1) for severity in severities)

        if agreement_count >= 2:
            highest_level = min(highest_level + 1, self.SEVERITY_ORDER['High'])

        for severity, level in self.SEVERITY_ORDER.items():
            if level == highest_level:
                return severity

        return 'Low'

    def _calculate_confidence(self, agreement_count: int) -> str:
        """Map agreement count to confidence."""
        if agreement_count >= 2:
            return self.CONFIDENCE_LEVELS[3]
        return self.CONFIDENCE_LEVELS[2]

    def _count_by_severity(self, findings: list) -> dict:
        """Count findings by severity level."""
        counts = {'High': 0, 'Medium': 0, 'Low': 0}
        for finding in findings:
            severity = finding.get('severity', 'Low')
            if severity in counts:
                counts[severity] += 1
        return counts

    def _calculate_quality_score(self, severity_counts: dict, total_issues: int) -> int:
        """
        Calculate overall code quality score (0-100).

        Formula:
        - Start with 100
        - Subtract 20 for each High severity issue
        - Subtract 10 for each Medium severity issue
        - Subtract 5 for each Low severity issue
        - Minimum score is 0
        """
        score = 100
        score -= severity_counts['High'] * 20
        score -= severity_counts['Medium'] * 10
        score -= severity_counts['Low'] * 5
        return max(0, score)

    def _get_llm_evaluation(self, findings: list) -> str:
        """Get LLM's evaluation summary."""
        if not findings:
            return "Code is in excellent condition!"

        # Prepare findings summary for LLM
        summary_text = f"Total issues: {len(findings)}\n\n"
        for i, finding in enumerate(findings[:10], 1):  # Top 10 issues
            summary_text += f"{i}. [{finding.get('severity', 'Low')}] {finding.get('issue', 'Issue')}\n"

        messages = [
            SystemMessage(content=EVALUATION_PROMPT),
            HumanMessage(content=f"Evaluate these code review findings:\n\n{summary_text}")
        ]

        try:
            response = self.llm.invoke(messages)
            return response.content
        except:
            return f"Found {len(findings)} issues across different severity levels."

# Made with Bob
