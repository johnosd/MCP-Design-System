"""Private browser lanes; merge completed evidence in selection order."""
import asyncio
import copy
from time import monotonic

from . import browser_scripts as scripts
from .capture import StateSnapshot
from .restoration import RestorationFailures


class EvidenceRecorder:
    def __init__(self, mode):
        self.mode = mode
        self.calls = []
        self.bundle = {'motion': {'observations': [], 'sequences': []}, 'gaps': []}

    def add(self, *args):
        self.calls.append(copy.deepcopy(args))


def merge_results(adapter, selected, completed, states, issues, resources, checkpoints):
    """Speculative later results never override an earlier circuit-breaker decision."""
    breaker = RestorationFailures()
    for index, action in enumerate(selected):
        if index not in completed:
            continue
        lane, state, local_issues, local_resources, local_checkpoints = completed[index]
        if breaker.blocked(action['frame_ref']):
            states.append(StateSnapshot(action['id'], action, status='ignored', reason='restoration_repeated_failure'))
            issues.append({'code': 'restoration_repeated_failure', 'state_id': action['id'],
                           'message': 'Ações dependentes de frame com restauração repetidamente indisponível ficaram pendentes.'})
            continue
        restoration = action.get('restoration', {})
        if restoration.get('status') == 'captured':
            breaker.reset(action['frame_ref'])
        elif restoration:
            breaker.record(action['frame_ref'], restoration.get('reason', 'unknown'))
        states.append(state)
        issues.extend(local_issues)
        resources.extend(local_resources)
        checkpoints.extend(local_checkpoints)
        adapter._representations.extend(lane._representations)
        adapter._revealed.update(lane._revealed)
        adapter._rotating.update(lane._rotating)
        adapter._state_motion.extend(lane._state_motion)
        adapter._motion_frames.extend(lane._motion_frames)
        adapter._motion_used_seconds += lane._motion_used_seconds
        adapter._motion_used_bytes += lane._motion_used_bytes
        for args in lane._evidence.calls:
            adapter._evidence.add(*args)
        for key in ('observations', 'sequences'):
            adapter._evidence.bundle['motion'].setdefault(key, []).extend(lane._evidence.bundle['motion'][key])
        adapter._evidence.bundle['gaps'].extend(lane._evidence.bundle['gaps'])
        for key, value in lane._ledger.counters.items():
            adapter._ledger.counters[key] += value


async def capture_states(adapter, page, url, mode, selected, reference, raw, issues, checkpoints, left):
    """Close the idle baseline before lanes compete for the shared context limit."""
    storage = await page.context.storage_state()
    await adapter._close_context(page.context)
    count = min(adapter._effective_degree, len(selected))
    queue = asyncio.Queue()
    for index, action in enumerate(selected):
        queue.put_nowait((index, action))
    completed = {}
    groups = set()
    frames = len(adapter._motion_frames)
    seconds = max(0, adapter.options.motion_seconds-adapter._motion_used_seconds)
    byte_budget = max(0, adapter.options.max_motion_bytes-adapter._motion_used_bytes)
    budgets = {}
    for index, action in enumerate(selected):
        key = action['frame_ref'], action['kind']
        if adapter.options.motion_mode == 'auto' and key not in groups and frames+2 <= adapter.options.max_motion_frames and seconds > .08:
            groups.add(key)
            slots = max(1, (adapter.options.max_motion_frames-frames)//2)
            window = seconds/slots
            budgets[index] = (window, byte_budget//slots)
            frames += 2
            seconds -= window
            byte_budget -= byte_budget//slots

    async def worker():
        context = None
        pending = set()
        lane = copy.copy(adapter)
        lane._ready_cache = {}
        lane._ledger = copy.copy(adapter._ledger)
        lane._ledger.counters = dict.fromkeys(adapter._ledger.counters, 0)
        lane._restore_policy = None
        lane._exploring = True
        local_raw = dict(raw)
        local_resources, local_issues = [], []
        try:
            browser = await lane._session.get()
            context, target, _ = await lane._open_page(browser, url, mode, left, monotonic()+left(),
                                                      local_resources, pending, local_raw, local_issues,
                                                      storage_state=storage)
            await context.add_init_script(scripts.READ_ONLY.replace('() => {', '{', 1))
            while not queue.empty() and left() > .01:
                index, action = queue.get_nowait()
                lane.log(f"Estado {index+1}/{len(selected)} · {mode} · {action['type']} · restaurando página e aplicando interação.")
                lane._evidence = EvidenceRecorder(mode)
                lane._representations, lane._state_motion, lane._motion_frames = [], [], []
                lane._revealed, lane._rotating = set(), set()
                lane._motion_used_seconds = lane._motion_used_bytes = 0
                lane._motion_sampled_groups = set()
                lane._assigned_motion_budget = budgets.get(index, (0, 0))
                lane._ledger.counters = dict.fromkeys(adapter._ledger.counters, 0)
                local_issues.clear(); local_resources.clear()
                local_checkpoints = []
                lane._checkpoints = local_checkpoints
                state = await lane._state(target, url, mode, action, reference, local_raw,
                                          local_issues, local_checkpoints, left)
                if pending:
                    await asyncio.gather(*pending)
                # A lane is reused, so freeze its result before consuming another action.
                frozen = copy.copy(lane)
                frozen._ledger = copy.copy(lane._ledger)
                frozen._ledger.counters = dict(lane._ledger.counters)
                completed[index] = frozen, state, list(local_issues), list(local_resources), local_checkpoints
        finally:
            for task in pending:
                task.cancel()
            if pending:
                await asyncio.gather(*pending, return_exceptions=True)
            if context:
                await lane._close_context(context)

    workers = [asyncio.create_task(worker()) for _ in range(count)]
    try:
        await asyncio.gather(*workers)
    finally:
        for task in workers:
            task.cancel()
        await asyncio.gather(*workers, return_exceptions=True)
        merge_results(adapter, selected, completed, adapter._states_observed, issues,
                      adapter._capture_resources, checkpoints)
    return tuple(adapter._states_observed)
