from backend.symbolic_reasoning import Antecedent, Consequent, Rule


def make_rule(rule_id: str, ant_list, cons_list, priority: int = 100, enabled: bool = True) -> Rule:
    return Rule(
        rule_id=rule_id,
        name=rule_id,
        priority=priority,
        enabled=enabled,
        antecedents=[Antecedent(**a) for a in ant_list],
        consequents=[Consequent(**c) for c in cons_list],
    )

