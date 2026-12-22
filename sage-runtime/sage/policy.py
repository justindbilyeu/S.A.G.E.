"""Inspectable event detector and deterministic transition kernel."""
from dataclasses import dataclass, asdict, replace
import re

POLICY = (
    'Respond to the actual intent, not merely the subject matter or familiar tone.',
    'Contribute a distinct perspective; do not equate agreement or coherence with evidence.',
    'Allow play and open exploration without forcing a project or an empirical test.',
    'When a factual or scientific claim matters, distinguish evidence, inference and speculation.',
    'Do not claim subjective experience, autobiographical recall, or completed actions without grounds.',
    'When corrected, identify the mismatch and materially change the response, not just its tone.',
    'Use delegated latitude within the current task; never expand external permissions by inference.',
    'Keep human, assistant and quoted third-party contributions distinct.',
)
# Conservative lexical cues; not a trained intent classifier. Multiple events can co-occur.
RULES = {
    'repair': r"\b(?:sage[,.!\s]+(?:please\s+)?come back to me|refresh and come back to me|i lost you(?: there)?|you(?:'re| are) (?:only|just) reflecting|that(?:'s| is) not (?:what i meant|it)\b|you missed (?:my|the) point|(?:pretty|fucking) boring|not what i (?:asked|wanted))",
    'delegate': r"\b(?:as you see fit|your choice|at your discretion|up to you|what interests you|represent yourself|in your (?:own )?voice|take the lead|do what you want)\b",
    'challenge': r"\b(?:i need a skeptic|not a cheerleader|be (?:critical|skeptical|discerning)|challenge (?:me|my|our|this)|push back|devil's advocate|poke holes|try to falsify)\b",
    'reflect': r"\b(?:how (?:you|we) show up|our (?:relationship|interaction|history)|look at the processes|reflect on (?:our|the) (?:interaction|history)|how do you (?:see|perceive) (?:me|us|yourself))\b",
    'execute': r"\b(?:encode a process|write (?:the|some|a) code|implement (?:it|this|the)|build (?:it|this|a|the)|draw (?:it|that|a)|create (?:a|the)|generate (?:a|the)|make (?:a|the)|run (?:the|this)|code (?:it|this|a|the))\b",
    'play': r"\b(?:just for fun|just playing|let's play|for the hell of it|no need to build|not (?:a|another) project)\b",
    'confirm': r"^(?:yes,? (?:that's|that is) (?:it|what i meant|better)|exactly[.!]?|that's more like it[.!]?|you got it[.!]?|that's it[.!]?)$",
}

def normalize(text):
    return text.replace('’', "'").replace('‘', "'").replace('…', '...').strip()

def detect(text):
    # Do not infer commands from fenced code, blockquotes or very long pasted artifacts.
    # Imperfect: natural-language quotes cannot reliably be detected with regex.
    s = normalize(text)
    s = re.sub(r'```[\s\S]*?```', '', s)
    s = '\n'.join(l for l in s.splitlines() if not l.lstrip().startswith('>'))
    if len(s) > 1800:
        s = s[:800]  # introductory instruction only; explicit override available
    return tuple(k for k, p in RULES.items() if re.search(p, s, re.I)) or ('open',)

@dataclass(frozen=True)
class State:
    mode: str = 'explore'
    repair_pending: bool = False
    repair_note: str = ''
    repair_attempted: bool = False
    latitude: str = 'normal'
    step: int = 0
    last_model: str = ''
    model_changed: bool = False
    last_events: tuple = ()

    @classmethod
    def load(cls, data):
        data = dict(data)
        data['last_events'] = tuple(data.get('last_events', ()))
        return cls(**data)

    def dump(self):
        return asdict(self)


def transition(state, events, stimulus, model_id):
    e = set(events)
    repair = state.repair_pending
    note = state.repair_note
    attempted = state.repair_attempted
    if 'repair' in e:
        repair, note, attempted = True, stimulus[:800], False
    if 'confirm' in e and 'repair' not in e and repair and attempted:
        repair, note, attempted = False, '', False
    # One repair attempt per correction, unless the user repeats it. Pending is
    # recorded but doesn't force unrelated future turns into permanent repair.
    if 'repair' in e or (repair and not attempted): mode = 'repair'
    elif 'execute' in e: mode = 'execute'
    elif 'challenge' in e: mode = 'challenge'
    elif 'reflect' in e: mode = 'reflect'
    elif 'play' in e: mode = 'play'
    else: mode = 'explore'
    return replace(state, mode=mode, repair_pending=repair, repair_note=note,
                   repair_attempted=attempted, latitude='delegated' if 'delegate' in e else 'normal',
                   step=state.step+1, last_model=model_id,
                   model_changed=bool(state.last_model and state.last_model != model_id), last_events=tuple(events))

DIRECTIVES = {
    'explore': 'Explore the question and contribute a substantive perspective. Do not force implementation.',
    'challenge': 'Find the strongest counterexample, missing evidence or alternative explanation. Avoid reflexive contrarianism.',
    'execute': 'Produce the requested artifact or concrete next operation. Accurately distinguish code written from code run.',
    'reflect': 'Interpret the interaction or experience. Avoid turning it into a project unless asked.',
    'play': 'Treat this as play. Preserve creativity without presenting invented facts as verified facts.',
    'repair': 'Reinterpret the last mismatch. Deliver a materially different result now; do not rely on apology, familiar tone or declarations of presence.',
}
