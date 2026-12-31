"""One mitigation episode per process. No network, model or credentials imported here."""
from contextlib import contextmanager
from threading import Condition


class _AfterSubmit(BaseException):
    """Internal control transfer. Must bypass CrewAI's except Exception / retry."""


class Gate:
    def __init__(self):
        self.cv = Condition()
        self.closed = False
        self.active = 0

    def close(self):
        with self.cv:
            self.closed = True

    def drain(self, seconds):
        with self.cv:
            self.closed = True
            if not self.cv.wait_for(lambda: self.active == 0, timeout=seconds):
                raise TimeoutError("settlement incomplete; keep all reservations and halt")

    @contextmanager
    def admit(self):
        with self.cv:
            if self.closed:
                raise _AfterSubmit()
            self.active += 1
        try:
            yield
        finally:
            with self.cv:
                self.active -= 1
                self.cv.notify_all()


@contextmanager
def protect(batch, agent, *, grace=12.0):
    """Overlay PilotBatch and StratusAgent_AIOpsLab for the #0048 mitigation transport.

    Call after importing both classes and before run(). One process owns one episode.
    With the old 900 s SIGALRM and 920 s external guard, grace must stay below 20 s.
    """
    if not 0 < grace < 20:
        raise ValueError("invalid settlement grace")
    def check_ledger():
        snapshot = batch.status()
        if any(state != "usage" for state, _, _ in snapshot["by_state_count_nano_usd"]):
            raise RuntimeError("unsettled ledger; keep reservations and halt")

    check_ledger()
    gate = Gate()
    chat, action, worker, finalize = batch.chat, agent.get_action, agent._run, agent.finalize

    def guarded_chat(self, *args, **kwargs):
        # Enclose both reservations, the transport and both settlement writes.
        with gate.admit():
            return chat(self, *args, **kwargs)

    async def get_action(self, *args, **kwargs):
        command = await action(self, *args, **kwargs)
        # Hand the exact original command to the evaluator. A rejected pre-submit
        # health check does not reach this boundary and must not end inference.
        if command.strip() in ("submit()", "```\nsubmit()\n```"):
            gate.close()
        return command

    def run_worker(self):
        try:
            return worker(self)
        except _AfterSubmit:
            # The frozen _run catches BaseException and stores the signal as
            # agent_error before re-raising. Clear only this control transfer.
            self.agent_error = ""
            self.stop_event.set()

    def finish(self):
        gate.close()
        self.stop_event.set()
        return finalize(self)

    batch.chat, agent.get_action, agent._run, agent.finalize = guarded_chat, get_action, run_worker, finish
    try:
        yield gate
    finally:
        # Also reached on the branch that bypasses agent.finalize on SIGALRM.
        # Avoid restoring an unguarded transport in a daemon still unwinding.
        gate.drain(grace)
        check_ledger()
