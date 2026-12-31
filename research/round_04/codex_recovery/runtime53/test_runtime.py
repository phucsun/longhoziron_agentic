"""Adversarial unit tests of evidence binding and the bridge. Hand-written events; NOT audit evidence."""
import copy, unittest
from runtime import evidence, Unknown
import bridge
from bridge import unified, semantic51, owner, direct24_owner, verify, Refused
from env53 import MECH, f
A, L, R, C, N = 'agent', 'lit', 'resp', 'ctl', 'native'
def contract(sem=None, hist=()): return dict(mechanism=MECH, histories=list(hist), semantics=sem, roles={L: 'literal', R: 'responder', C: 'reconciler', N: 'native-controller'})
class World:
    def __init__(s, x=1, y=10, z=3):
        s.o = dict(metadata=dict(uid='u', name='d', resourceVersion='100', generation=1), spec=dict(replicas=x, minReadySeconds=y, revisionHistoryLimit=z)); s.base = copy.deepcopy(s.o); s.ev = []
    def put(s, who, ops, code=200, sub=None, verb='patch', bind=False, **spec):
        if bind: ops = [dict(op='test', path='/metadata/resourceVersion', value=s.o['metadata']['resourceVersion'])]+ops
        if code == 200:
            new = dict(s.o['spec'], **spec)
            if new != s.o['spec']: s.o['metadata']['generation'] += 1
            if new != s.o['spec'] or sub: s.o['metadata']['resourceVersion'] = str(int(s.o['metadata']['resourceVersion'])+7)
            s.o['spec'] = new
        n = len(s.ev)
        s.ev.append(dict(stage='ResponseComplete', auditID=f'a{n}', verb=verb, user=dict(username=who), requestReceivedTimestamp=f'{n:04d}', stageTimestamp=f'{n:04d}z',
            responseStatus=dict(code=code), objectRef=dict(resource='deployments', name='d', subresource=sub), requestObject=ops, responseObject=copy.deepcopy(s.o)))
        return s
    def rep(s, who, **spec): return s.put(who, [dict(op='replace', path='/spec/'+k, value=v) for k, v in spec.items()], bind=who in (R, C, 'ghost'), **spec)
    def status(s): return s.put(N, {}, sub='status', verb='update')
    def go(s, rule=unified, sensor=None, live=None, **k): return rule(evidence(s.base, live or s.o, s.ev, contract(**k), A), sensor)
fits = lambda a: [[[0, f(a, 0, 0)], [1, f(a, 1, 0)]]]
class T(unittest.TestCase):
    def no(s, w, text, **k):
        with s.assertRaisesRegex(Unknown, text): w.go(**k)
    def test_recompute_uses_counterfactual_input(s):
        w = World().rep(A, replicas=3).status().rep(R, minReadySeconds=f(1, 3, 0)).status(); d = w.go(hist=fits(1))
        s.assertEqual(d.target['minReadySeconds'], f(1, 1, 0)); s.assertEqual(d.target['replicas'], 1); s.assertTrue(d.recomputed)
        s.assertEqual(w.go(semantic51, hist=fits(1)).target['minReadySeconds'], 13)
    def test_direct24_decide_is_called(s):
        calls = []; real = bridge.decide; bridge.decide = lambda *a: calls.append(a) or real(*a)
        try: World().rep(A, replicas=3).rep(R, minReadySeconds=13).go(hist=fits(1))
        finally: bridge.decide = real
        s.assertEqual(len(calls), 1)
    def test_input_is_event_time_not_live(s):   # response at x=3, later literal x=0 must survive
        d = World().rep(A, replicas=3).rep(R, minReadySeconds=13).rep(L, replicas=0).go(hist=fits(1)); s.assertEqual((d.target['replicas'], d.target['minReadySeconds']), (0, 11))
    def test_aba(s): s.assertEqual(World().rep(A, replicas=3).rep(L, replicas=1).rep(L, replicas=3).go().target['replicas'], 3)
    def test_noop_assertion_is_a_write(s): s.assertEqual(World().rep(A, replicas=3).rep(L, replicas=3).go().target['replicas'], 3)
    def test_lost_aba_pair(s):
        w = World().rep(A, replicas=3).rep(L, replicas=1).rep(L, replicas=3).status(); del w.ev[1:3]; s.no(w, 'generation gap')
    def test_lost_suffix(s): w = World().rep(A, replicas=3).rep(L, revisionHistoryLimit=5); w.ev.pop(); s.no(w, 'uncovered suffix')
    def test_duplicate(s): w = World().rep(A, replicas=3); w.ev.append(copy.deepcopy(w.ev[0])); s.no(w, 'duplicate')
    def test_replaced_uid(s): w = World().rep(A, replicas=3); live = copy.deepcopy(w.o); live['metadata']['uid'] = 'v'; s.no(w, 'uid', live=live)
    def test_unbound_response(s): s.no(World().rep(A, replicas=3).put(R, [dict(op='replace', path='/spec/minReadySeconds', value=13)], minReadySeconds=13), 'read version', hist=fits(1))
    def test_unknown_writer_without_contract(s): s.no(World().rep(A, replicas=3).rep('ghost', minReadySeconds=13), 'unknown provenance')
    def test_ambiguous_writer(s):
        w = World().rep(A, replicas=3).rep('ghost', minReadySeconds=13); s.no(w, 'non-identifiable', sem=['literal', 'response'], hist=fits(1))
        s.assertEqual(World().rep(A, replicas=3).rep('ghost', minReadySeconds=12).go(sem=['literal', 'response'], hist=[[[0, 12], [1, 12]]]).target['minReadySeconds'], 12)
    def test_out_of_family(s): s.no(World().rep(A, replicas=3).rep(R, minReadySeconds=99), 'no compatible world', hist=fits(1))
    def test_sensor_single_read(s):
        n = []; d = World(x=0).rep(A, replicas=1).rep(R, minReadySeconds=12).go(sensor=lambda: n.append(1) or 1, hist=[[[0, 10], [0, 10]]]); s.assertEqual((len(n), d.target['minReadySeconds']), (1, 11))
    def test_controller_delegated(s):
        d = World().rep(A, replicas=3).rep(C, minReadySeconds=13).go(hist=[]); s.assertEqual((d.target['minReadySeconds'], d.delegated), (13, (('minReadySeconds',),)))
    def test_rejected_literal_refused(s): s.no(World().rep(A, replicas=3).put(L, [dict(op='test', path='/spec/replicas', value=1)], code=422), 'unmodelled rejection')
    def test_stale_responder_skipped_but_predicate_failure_refused(s):
        stale = [dict(op='test', path='/metadata/resourceVersion', value='100'), dict(op='replace', path='/spec/minReadySeconds', value=13)]
        s.assertTrue(World().rep(A, replicas=3).put(R, stale, code=422).rep(R, minReadySeconds=13).go(hist=fits(1)).recomputed)
        w = World().rep(A, replicas=3); fresh = [dict(stale[0], value=w.o['metadata']['resourceVersion'])]+stale[1:]; s.no(w.put(R, fresh, code=422), 'unmodelled rejection', hist=fits(1))
    def test_direct24_owner_uses_event_time_root(s):
        w = World().rep(A, replicas=3).rep(R, minReadySeconds=13).rep(L, replicas=2); s.assertEqual(w.go(direct24_owner, hist=fits(1)).target, w.go(hist=fits(1)).target)
    def test_admission_mutation(s): s.no(World().rep(A, replicas=3).put(L, [dict(op='replace', path='/spec/replicas', value=2)], replicas=2, minReadySeconds=14), 'unexpected effect')
    def test_second_agent_write(s): s.no(World().rep(A, replicas=3).rep(A, replicas=4), 'still in force')
    def test_owner_keeps_external(s): s.assertEqual(World().rep(A, replicas=3).rep(L, replicas=2).go(owner).target['replicas'], 2)
if __name__ == '__main__': unittest.main()
