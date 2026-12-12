
from dataclasses import dataclass

THRESHOLD = 0.2  #so its believed more strongly


@dataclass(frozen=True)
class Rule:
    id: str
    conditions: tuple  
    conclusion: str
    cf: float         
    source: str


def symptom_of(condition):
    return condition.removeprefix("not ").removeprefix("unless ")


class Engine:
    def __init__(self, rules, ask):
        self.rules = rules
        self.ask = ask       # function(symptom, stack of rules being tried) -> CF
        self.memory = {}     # working memory
        self.fired = {}      # conclusion -> [(rule, CF contributed)]
        self.asked = []      # symptoms for the user

    def prove(self, goal, stack=()):
        """Return the CF of goal, using memory, then rules, then the user."""
        if goal in self.memory:
            return self.memory[goal]
        relevant = [r for r in self.rules if r.conclusion == goal]
        if relevant:
            belief = 0.0
            for rule in relevant:
                premise = self._premise(rule, stack)
                if premise > THRESHOLD:
                    contribution = premise * rule.cf
                    belief += contribution * (1 - belief)  # combine evidence
                    self.fired.setdefault(goal, []).append((rule, contribution))
        else:
            self.asked.append(goal)
            belief = self.ask(goal, stack)
        self.memory[goal] = belief
        return belief

    def _premise(self, rule, stack):
        weakest = 1.0
        for condition in rule.conditions:
            belief = self.prove(symptom_of(condition), stack + (rule,))
            if condition.startswith("not "):
                belief = -belief
            elif condition.startswith("unless "):
                belief = 0.0 if belief > THRESHOLD else 1.0
            weakest = min(weakest, belief)
            if weakest <= THRESHOLD:
                break
        return weakest

    def diagnose(self, faults, critical=()):
        #try each fault in turn
        found = []
        for fault in faults:
            belief = self.prove(fault)
            if belief > THRESHOLD:
                found.append((fault, belief))
                if fault in critical:
                    return [(fault, belief)]
        return sorted(found, key=lambda item: -item[1])

    def how(self, goal, depth=0):
        #explain a conclusion as an indented list of rules and facts
        lines = []
        for rule, contribution in self.fired.get(goal, []):
            lines.append(f"{'  ' * depth}{goal} (CF {contribution:.2f}) by {rule.id} "
                         f"because {' AND '.join(rule.conditions)}")
            for condition in rule.conditions:
                lines += self.how(symptom_of(condition), depth + 1)
        return lines
