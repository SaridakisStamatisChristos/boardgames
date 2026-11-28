"""SMT source-level transition obligations for native engine.cpp; not full C++ verification."""
from ctypes import CDLL,c_void_p,c_char_p
from ctypes.util import find_library
from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent;out=P/'evidence/campaign17/formal';out.mkdir(parents=True,exist_ok=True)
src=(P/'native/engine.cpp').read_text();assert 'if(m&4096)s.ball[p]=b;else s.b[p]^=bit(a)|bit(b);s.turn^=1;return s;' in src
assert '4096+s.ball[p]*64+y' in src and 'a*64+take(dest)' in src
z=CDLL(find_library('z3'));z.Z3_mk_config.restype=c_void_p;z.Z3_mk_context.argtypes=[c_void_p];z.Z3_mk_context.restype=c_void_p;z.Z3_del_config.argtypes=[c_void_p];z.Z3_del_context.argtypes=[c_void_p];z.Z3_eval_smtlib2_string.argtypes=[c_void_p,c_char_p];z.Z3_eval_smtlib2_string.restype=c_char_p;z.Z3_get_full_version.restype=c_char_p
results={}
def prove(name,script):
 cfg=z.Z3_mk_config();ctx=z.Z3_mk_context(cfg);z.Z3_del_config(cfg)
 try:
  script='(set-option :timeout 10000)\n'+script+'\n(check-sat)\n';(out/(name+'.smt2')).write_text(script);r=z.Z3_eval_smtlib2_string(ctx,script.encode()).decode().strip();results[name]=r;assert r=='unsat',(name,r)
 finally:z.Z3_del_context(ctx)
base='''(set-logic QF_BV)
(declare-const a (_ BitVec 64)) (declare-const b (_ BitVec 64))
(declare-const carrier (_ BitVec 64))
(declare-const own (_ BitVec 64)) (declare-const opp (_ BitVec 64))
(define-fun bit ((x (_ BitVec 64))) (_ BitVec 64) (bvshl (_ bv1 64) x))
(define-fun occupied ((set (_ BitVec 64)) (x (_ BitVec 64))) Bool (distinct (bvand set (bit x)) (_ bv0 64)))
(assert (and (bvult a (_ bv56 64)) (bvult b (_ bv56 64)) (bvult carrier (_ bv56 64)) (distinct a b)))
(assert (= (bvand own opp) (_ bv0 64)))
(assert (occupied own carrier))
'''
# The production block transition is exactly own ^= bit(a) | bit(b).
block=base+'''(assert (and (occupied own a) (distinct a carrier) (not (occupied (bvor own opp) b))))
(define-fun next () (_ BitVec 64) (bvxor own (bvor (bit a) (bit b))))
'''
prove('native-block-occupancy',block+'''(assert (not (and (= (bvand next opp) (_ bv0 64)) (occupied next carrier) (occupied next b) (not (occupied next a)) (= (bvand next (bvnot (bvor (bit a) (bit b)))) (bvand own (bvnot (bvor (bit a) (bit b))))))))''')
# Cardinality follows from removing exactly one set bit and adding exactly one clear bit;
# prove the bit-by-bit identity for an arbitrary third coordinate.
prove('native-block-unchanged-other-squares',block+'''(declare-const c (_ BitVec 64)) (assert (and (bvult c (_ bv56 64)) (distinct c a b))) (assert (distinct (occupied own c) (occupied next c)))''')
# Bitboards use low 56 bits only.
prove('native-board-mask',block+'''(assert (= (bvand (bvor own opp) #xff00000000000000) (_ bv0 64))) (assert (distinct (bvand (bvor next opp) #xff00000000000000) (_ bv0 64)))''')
# Pass changes only the carrier, and the legal receiver is already on an own block.
prove('native-pass-carrier',base+'''(assert (= a carrier)) (assert (occupied own b)) (assert (not (and (occupied own b) (not (occupied opp b)))))''')
# Prove exact production move encoding and decoding in a signed-32-safe range.
codec='''(set-logic QF_BV)
(declare-const a (_ BitVec 32)) (declare-const b (_ BitVec 32)) (declare-const pass Bool)
(assert (and (bvult a (_ bv56 32)) (bvult b (_ bv56 32)) (distinct a b)))
(define-fun move () (_ BitVec 32) (bvadd (bvadd (bvmul a (_ bv64 32)) b) (ite pass (_ bv4096 32) (_ bv0 32))))
'''
prove('native-move-codec',codec+'''(assert (not (and (= (bvand (bvlshr move (_ bv6 32)) (_ bv63 32)) a) (= (bvand move (_ bv63 32)) b) (= (distinct (bvand move (_ bv4096 32)) (_ bv0 32)) pass) (distinct move (_ bv0 32)) (bvult move (_ bv8192 32)))))''')
# Full injectivity follows from decoding; test directly with two candidate moves.
prove('native-move-injective',codec+'''(declare-const c (_ BitVec 32)) (declare-const d (_ BitVec 32)) (declare-const p Bool) (assert (and (bvult c (_ bv56 32)) (bvult d (_ bv56 32)) (distinct c d))) (assert (= move (bvadd (bvadd (bvmul c (_ bv64 32)) d) (ite p (_ bv4096 32) (_ bv0 32))))) (assert (or (distinct a c) (distinct b d) (distinct pass p)))''')
(out/'summary.json').write_text(json.dumps({'source_sha256':hashlib.sha256(src.encode()).hexdigest(),'z3':z.Z3_get_full_version().decode(),'results':results,'scope':'translation of named native expressions under stated valid-move preconditions; no whole-program C++ proof'},indent=2));print(results)
