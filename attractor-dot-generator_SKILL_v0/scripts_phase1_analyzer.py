"""
Phase 1: ANALYZE & PROPOSE

Modules for analyzing BDD features and proposing SpecFlow structure.
"""

from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Set, Tuple
import re


@dataclass
class Scenario:
    """Represents a single Gherkin scenario"""
    name: str
    steps: List[str]
    given_steps: List[str] = field(default_factory=list)
    when_steps: List[str] = field(default_factory=list)
    then_steps: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Parse steps into Given/When/Then"""
        for step in self.steps:
            if step.startswith("Given"):
                self.given_steps.append(step)
            elif step.startswith("When"):
                self.when_steps.append(step)
            elif step.startswith("Then"):
                self.then_steps.append(step)
            elif step.startswith("And"):
                # And steps belong to whatever came before
                if self.then_steps:
                    self.then_steps.append(step)
                elif self.when_steps:
                    self.when_steps.append(step)
                elif self.given_steps:
                    self.given_steps.append(step)


@dataclass
class Feature:
    """Represents a Gherkin feature file"""
    name: str
    description: str
    scenarios: List[Scenario]


@dataclass
class Entity:
    """Represents a domain entity extracted from scenarios"""
    name: str
    properties: Set[str] = field(default_factory=set)
    operations: Set[str] = field(default_factory=set)


@dataclass
class DomainModel:
    """Represents extracted domain from all features"""
    entities: Dict[str, Entity] = field(default_factory=dict)
    relationships: List[Tuple[str, str]] = field(default_factory=list)  # (source, target)


class GherkinParser:
    """Parse Gherkin .feature files into structured format"""
    
    def __init__(self, feature_file: Path):
        self.feature_file = feature_file
        self.content = feature_file.read_text()
    
    def parse(self) -> Feature:
        """Parse feature file and return Feature object"""
        lines = self.content.split('\n')
        
        feature_name = None
        feature_description = None
        scenarios = []
        
        current_scenario = None
        current_steps = []
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('Feature:'):
                feature_name = line.replace('Feature:', '').strip()
            
            elif line.startswith('Scenario:'):
                # Save previous scenario
                if current_scenario and current_steps:
                    scenarios.append(Scenario(current_scenario, current_steps))
                
                # Start new scenario
                current_scenario = line.replace('Scenario:', '').strip()
                current_steps = []
            
            elif line and (line.startswith('Given') or line.startswith('When') or 
                          line.startswith('Then') or line.startswith('And')):
                # Extract step (remove keyword)
                step = line
                current_steps.append(step)
        
        # Don't forget last scenario
        if current_scenario and current_steps:
            scenarios.append(Scenario(current_scenario, current_steps))
        
        return Feature(
            name=feature_name or self.feature_file.stem,
            description=feature_description or "",
            scenarios=scenarios
        )


class DomainExtractor:
    """Extract domain entities and operations from BDD scenarios"""
    
    def __init__(self, features: Dict[str, Feature]):
        self.features = features
    
    def extract(self) -> DomainModel:
        """Extract domain model from features"""
        domain = DomainModel()
        
        for feature_name, feature in self.features.items():
            for scenario in feature.scenarios:
                # Extract entities from When/Then steps
                self._extract_from_steps(scenario.when_steps, domain)
                self._extract_from_steps(scenario.then_steps, domain)
        
        return domain
    
    def _extract_from_steps(self, steps: List[str], domain: DomainModel):
        """Extract entities and operations from steps"""
        for step in steps:
            # Look for patterns like "user creates task", "task appears", etc.
            # Simple heuristic: capitalized words are likely entities
            words = step.split()
            
            for i, word in enumerate(words):
                if word[0].isupper() and word not in ['When', 'Then', 'Given', 'And']:
                    # Likely an entity
                    entity_name = word.rstrip('s')  # Pluralize
                    
                    if entity_name not in domain.entities:
                        domain.entities[entity_name] = Entity(entity_name)
                    
                    # Extract operation (next verb-like word)
                    if i + 1 < len(words):
                        verb = words[i + 1]
                        if verb not in ['is', 'to', 'the', 'a', 'and']:
                            domain.entities[entity_name].operations.add(verb)
        
        return domain


class PatternAnalyzer:
    """Analyze BDD patterns to find DRY opportunities and parameterization"""
    
    def __init__(self, features: Dict[str, Feature], domain: DomainModel):
        self.features = features
        self.domain = domain
    
    def analyze(self) -> Dict:
        """Analyze and return recommendations"""
        recommendations = {
            'parameterization': self._find_parameterization(),
            'shared_steps': self._find_shared_steps(),
            'organization': self._recommend_organization(),
        }
        return recommendations
    
    def _find_parameterization(self) -> List[Dict]:
        """Find scenarios that should be parameterized"""
        parameterized = []
        
        for feature_name, feature in self.features.items():
            # Group scenarios by operation (e.g., "Create task")
            operations = {}
            
            for scenario in feature.scenarios:
                # Extract main operation from When step
                if scenario.when_steps:
                    operation = scenario.when_steps[0]
                    if operation not in operations:
                        operations[operation] = []
                    operations[operation].append(scenario)
            
            # Find variations that could be parameterized
            for operation, scenarios_list in operations.items():
                if len(scenarios_list) > 2:
                    parameterized.append({
                        'operation': operation,
                        'scenarios': [s.name for s in scenarios_list],
                        'benefit': f'Consolidate {len(scenarios_list)} scenarios into 1 parameterized step'
                    })
        
        return parameterized
    
    def _find_shared_steps(self) -> List[str]:
        """Find steps that appear in multiple features/scenarios"""
        step_counts = {}
        
        for feature_name, feature in self.features.items():
            for scenario in feature.scenarios:
                for step in scenario.given_steps + scenario.when_steps + scenario.then_steps:
                    # Normalize step for comparison
                    normalized = step.lower()
                    step_counts[step] = step_counts.get(step, 0) + 1
        
        # Steps that appear 3+ times are candidates for sharing
        shared = [step for step, count in step_counts.items() if count >= 3]
        return shared
    
    def _recommend_organization(self) -> Dict:
        """Recommend file organization for step definitions"""
        return {
            'approach': 'One step file per feature',
            'rationale': 'Clear organization, easy to find steps, mirrors domain structure',
            'shared_file': 'CommonSteps.cs for shared authentication and utility steps'
        }


class ProposalFormatter:
    """Format analysis results into a readable proposal document"""
    
    def __init__(self, features: Dict[str, Feature], domain: DomainModel, patterns: Dict):
        self.features = features
        self.domain = domain
        self.patterns = patterns
    
    def generate(self) -> str:
        """Generate proposal.md document"""
        lines = []
        
        lines.append("# BDD Feature Analysis - SpecFlow Structure Proposal\n")
        
        # Input summary
        lines.append("## Input Analysis\n")
        total_scenarios = sum(len(f.scenarios) for f in self.features.values())
        lines.append(f"**Features**: {len(self.features)}\n")
        lines.append(f"**Total Scenarios**: {total_scenarios}\n\n")
        
        for feature_name, feature in self.features.items():
            lines.append(f"- {feature.name}: {len(feature.scenarios)} scenarios\n")
        
        # Domain extraction
        lines.append(f"\n## Domain Model Extracted\n\n")
        lines.append(f"**Entities**: {', '.join(sorted(self.domain.entities.keys()))}\n\n")
        
        for entity_name, entity in sorted(self.domain.entities.items()):
            operations = ', '.join(sorted(entity.operations)) if entity.operations else '(operations extracted from scenarios)'
            lines.append(f"- **{entity_name}**: {operations}\n")
        
        # Proposed organization
        lines.append(f"\n## Proposed Step Definition Structure\n\n")
        
        lines.append("### File Organization (One Feature → One Step File)\n\n")
        lines.append("```\nfeatures/\n")
        
        for feature_name, feature in sorted(self.features.items()):
            step_class_name = "".join(word.capitalize() for word in feature.name.split()) + "Steps"
            lines.append(f"├── {feature.name}\n")
            lines.append(f"│   └── {step_class_name}.cs\n")
        
        lines.append("└── CommonSteps.cs (shared authentication, utility steps)\n```\n\n")
        
        # Parameterization opportunities
        if self.patterns['parameterization']:
            lines.append("### Parameterization Opportunities\n\n")
            for param in self.patterns['parameterization']:
                lines.append(f"**{param['operation']}**\n")
                lines.append(f"- Scenarios: {', '.join(param['scenarios'][:3])}")
                if len(param['scenarios']) > 3:
                    lines.append(f", ... ({len(param['scenarios'])} total)")
                lines.append(f"\n- Benefit: {param['benefit']}\n\n")
        
        # Shared steps
        if self.patterns['shared_steps']:
            lines.append("### Shared Steps (DRY)\n\n")
            lines.append("These steps appear in multiple scenarios and should be in CommonSteps.cs:\n\n")
            for step in self.patterns['shared_steps'][:5]:
                lines.append(f"- {step}\n")
            if len(self.patterns['shared_steps']) > 5:
                lines.append(f"- ... and {len(self.patterns['shared_steps']) - 5} more\n")
            lines.append("\n")
        
        # Sizing estimate
        lines.append("## Sizing Estimate\n\n")
        lines.append(f"- **Step Files**: {len(self.features)} (one per feature) + CommonSteps.cs\n")
        lines.append(f"- **Total Step Methods**: ~{total_scenarios} (one per scenario)\n")
        lines.append(f"- **Parameterized Steps**: {len(self.patterns['parameterization'])} (handles scenario variations)\n")
        lines.append(f"- **Expected Code**: ~2,000-2,500 lines of SpecFlow step definitions\n\n")
        
        # Next steps
        lines.append("## Your Options\n\n")
        lines.append("1. **Accept**: This structure looks good, proceed to Phase 2\n")
        lines.append("2. **Modify**: Combine some files, add more parameterization, adjust organization\n")
        lines.append("3. **Skip**: Ignore proposal, generate DOT with default structure\n\n")
        
        lines.append("**Decision**: Let Claude know which option you prefer.\n")
        
        return "".join(lines)
