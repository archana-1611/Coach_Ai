"""
Module 2: First-Order Logic (FOL) Engine
Provides AST representations for Terms, Variables, Constants, Predicates, Clauses,
along with Robinson's FOL Unification algorithm with occurs-check.
"""

from typing import List, Dict, Any, Optional, Set, Tuple, Union


class Term:
    """Base class for First-Order Logic Terms."""
    def __init__(self, name: str):
        self.name = str(name)

    def is_variable(self) -> bool:
        return False

    def __eq__(self, other):
        if not isinstance(other, Term):
            return False
        return self.name == other.name and type(self) is type(other)

    def __hash__(self):
        return hash((self.__class__.__name__, self.name))

    def __repr__(self):
        return self.name


class Variable(Term):
    """FOL Variable (starts with '?' or uppercase by convention)."""
    def __init__(self, name: str):
        super().__init__(name)

    def is_variable(self) -> bool:
        return True

    def __repr__(self):
        return f"?{self.name}" if not self.name.startswith("?") else self.name


class Constant(Term):
    """FOL Constant (ground entity or value)."""
    def __init__(self, name: Any):
        super().__init__(str(name))

    def is_variable(self) -> bool:
        return False

    def __repr__(self):
        return self.name


class Predicate:
    """FOL Predicate representing a relation: Name(arg1, arg2, ...)."""
    def __init__(self, name: str, args: List[Union[Term, str]]):
        self.name = name
        self.args: List[Term] = [
            arg if isinstance(arg, Term) else (Variable(arg[1:]) if arg.startswith("?") else Constant(arg))
            for arg in args
        ]

    def is_ground(self) -> bool:
        """Check if predicate contains only constants (no variables)."""
        return not any(arg.is_variable() for arg in self.args)

    def apply_subst(self, subst: 'Substitution') -> 'Predicate':
        """Apply a substitution mapping to all arguments in the predicate."""
        new_args = [subst.apply_term(arg) for arg in self.args]
        return Predicate(self.name, new_args)

    def get_variables(self) -> Set[Variable]:
        return {arg for arg in self.args if arg.is_variable()}

    def __eq__(self, other):
        if not isinstance(other, Predicate):
            return False
        return self.name == other.name and self.args == other.args

    def __hash__(self):
        return hash((self.name, tuple(self.args)))

    def __repr__(self):
        args_str = ", ".join(repr(a) for a in self.args)
        return f"{self.name}({args_str})"


class Clause:
    """Definite Horn Clause: Head :- Body1, Body2, ..."""
    def __init__(self, head: Predicate, body: Optional[List[Predicate]] = None, name: str = ""):
        self.head = head
        self.body = body if body is not None else []
        self.name = name

    def is_fact(self) -> bool:
        return len(self.body) == 0

    def get_variables(self) -> Set[Variable]:
        vars_set = self.head.get_variables()
        for b in self.body:
            vars_set.update(b.get_variables())
        return vars_set

    def standardize_apart(self, counter: int) -> 'Clause':
        """Rename all variables with a unique suffix to prevent variable capture."""
        subst = Substitution()
        for var in self.get_variables():
            new_var = Variable(f"{var.name}_{counter}")
            subst.bind(var, new_var)
        new_head = self.head.apply_subst(subst)
        new_body = [b.apply_subst(subst) for b in self.body]
        return Clause(new_head, new_body, name=self.name)

    def __repr__(self):
        if self.is_fact():
            return f"{self.head}."
        body_str = ", ".join(repr(b) for b in self.body)
        rule_prefix = f"[{self.name}] " if self.name else ""
        return f"{rule_prefix}{self.head} :- {body_str}."


class Substitution:
    """Substitution map theta = {Variable: Term}."""
    def __init__(self, mapping: Optional[Dict[Variable, Term]] = None):
        self.mapping: Dict[Variable, Term] = dict(mapping) if mapping else {}

    def bind(self, var: Variable, term: Term):
        self.mapping[var] = term

    def lookup(self, var: Variable) -> Optional[Term]:
        return self.mapping.get(var)

    def apply_term(self, term: Term) -> Term:
        curr = term
        while curr.is_variable() and curr in self.mapping:
            curr = self.mapping[curr]
        return curr

    def copy(self) -> 'Substitution':
        return Substitution(dict(self.mapping))

    def __repr__(self):
        entries = [f"{k} / {v}" for k, v in self.mapping.items()]
        return "{" + ", ".join(entries) + "}"


def occurs_check(var: Variable, term: Term, subst: Substitution) -> bool:
    """Check if variable occurs inside term to prevent infinite cyclical terms."""
    term = subst.apply_term(term)
    if var == term:
        return True
    return False


def unify(x: Union[Term, Predicate], y: Union[Term, Predicate], subst: Optional[Substitution] = None) -> Optional[Substitution]:
    """
    Standard Robinson FOL Unification Algorithm.
    Returns the Most General Unifier (MGU) theta, or None if terms cannot unify.
    """
    if subst is None:
        subst = Substitution()

    if subst is None:
        return None

    if isinstance(x, Predicate) and isinstance(y, Predicate):
        if x.name != y.name or len(x.args) != len(y.args):
            return None
        curr_subst = subst
        for ax, ay in zip(x.args, y.args):
            curr_subst = unify(ax, ay, curr_subst)
            if curr_subst is None:
                return None
        return curr_subst

    # Both are Terms
    x = subst.apply_term(x)
    y = subst.apply_term(y)

    if x == y:
        return subst

    if x.is_variable():
        return unify_var(x, y, subst)

    if y.is_variable():
        return unify_var(y, x, subst)

    return None


def unify_var(var: Variable, term: Term, subst: Substitution) -> Optional[Substitution]:
    """Unify a variable with a term, checking occurs-check."""
    if var in subst.mapping:
        return unify(subst.mapping[var], term, subst)
    if term.is_variable() and term in subst.mapping:
        return unify(var, subst.mapping[term], subst)
    if occurs_check(var, term, subst):
        return None

    new_subst = subst.copy()
    new_subst.bind(var, term)
    return new_subst

