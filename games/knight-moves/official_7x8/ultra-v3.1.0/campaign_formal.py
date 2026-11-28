"""SMT checks of mathematical search/representation invariants, not a C++ source proof.
Uses the system Z3 C API through ctypes (no Python package needed)."""
from ctypes import CDLL,c_void_p,c_char_p
from ctypes.util import find_library
from pathlib import Path
import json
z=CDLL(find_library('z3'));z.Z3_mk_config.restype=c_void_p;z.Z3_mk_context.argtypes=[c_void_p];z.Z3_mk_context.restype=c_void_p;z.Z3_del_config.argtypes=[c_void_p];z.Z3_del_context.argtypes=[c_void_p];z.Z3_eval_smtlib2_string.argtypes=[c_void_p,c_char_p];z.Z3_eval_smtlib2_string.restype=c_char_p;z.Z3_get_full_version.restype=c_char_p
P=Path(__file__).resolve().parent/'evidence/campaign13/repair';results={}
def prove(name,script):
 cfg=z.Z3_mk_config();ctx=z.Z3_mk_context(cfg);z.Z3_del_config(cfg)
 try:
  script='(set-option :timeout 10000)\n'+script+'\n(check-sat)\n';(P/(name+'.smt2')).write_text(script);r=z.Z3_eval_smtlib2_string(ctx,script.encode()).decode().strip();results[name]=r;assert r=='unsat',(name,r)
 finally:z.Z3_del_context(ctx)
# The max-node fail-soft contract under dynamic alpha and early cutoffs.
# Child return y is exact within the window, an upper bound on fail-low,
# a lower bound on fail-high. Test symbolic, unbounded integer utilities.
for n in [1,2,4,8]:
 s=['(set-logic QF_LIA)','(define-fun mx ((x Int)(y Int)) Int (ite (> x y) x y))','(declare-const a Int)','(declare-const b Int)','(assert (< a b))']
 for i in range(n):s += [f'(declare-const x{i} Int)',f'(declare-const y{i} Int)']
 s+=['(define-fun a0 () Int a)','(define-fun live0 () Bool true)']
 for i in range(n):
  # At most 4 non-carrier knights * 8 destinations + 4 sphere targets = 36.
  s += [f'(assert (=> live{i} (and (=> (<= y{i} a{i}) (<= x{i} y{i})) (=> (>= y{i} b) (>= x{i} y{i})) (=> (and (> y{i} a{i}) (< y{i} b)) (= x{i} y{i})))))',f'(define-fun a{i+1} () Int (ite live{i} (mx a{i} y{i}) a{i}))',f'(define-fun live{i+1} () Bool (and live{i} (< y{i} b)))']
  s += [f'(define-fun v{i} () Int '+(f'y{i}' if i==0 else f'(ite live{i} (mx v{i-1} y{i}) v{i-1})')+')']
 true='x0'
 for i in range(1,n):true=f'(mx {true} x{i})'
 s += [f'(define-fun truth () Int {true})',f'(define-fun result () Int v{n-1})','(assert (not (and (=> (<= result a) (<= truth result)) (=> (>= result b) (>= truth result)) (=> (and (> result a) (< result b)) (= result truth)))))']
 prove('failsoft-'+str(n),'\n'.join(s))
# Induction step: aggregate arbitrary prefix with one more child, or preserve
# a cutoff. Base case above plus this step covers every finite branching factor.
prove('failsoft-induction-step','''(set-logic QF_LIA)
(define-fun mx ((x Int)(y Int)) Int (ite (> x y) x y))
(define-fun contract ((r Int)(v Int)(a Int)(b Int)) Bool (and (=> (<= r a) (<= v r)) (=> (>= r b) (>= v r)) (=> (and (> r a)(< r b)) (= v r))))
(declare-const a Int)(declare-const b Int)(declare-const r Int)(declare-const t Int)(declare-const x Int)(declare-const y Int)
(assert (< a b))(assert (contract r t a b))
(assert (=> (< r b) (contract y x (mx a r) b)))
(assert (not (contract (ite (>= r b) r (mx r y)) (mx t x) a b)))''')
prove('mate-distance','''(set-logic QF_LIA)
(declare-const d Int)(declare-const p Int)(declare-const q Int)
(assert (and (>= d 0)(<= d 32)(>= p 0)(<= p 32)(>= q 0)(<= q 32)))
(define-fun w () Int (- 100000 d p))(define-fun l () Int (+ (- 100000) d p))
(define-fun encode ((v Int)(ply Int)) Int (ite (> v 99000) (+ v ply) (ite (< v (- 99000)) (- v ply) v)))
(define-fun decode ((v Int)(ply Int)) Int (ite (> v 99000) (- v ply) (ite (< v (- 99000)) (+ v ply) v)))
(assert (not (and (= (decode (encode w p) q) (- 100000 d q)) (= (decode (encode l p) q) (+ (- 100000) d q)))))''')
# C++ meta packs two six-bit sphere positions, turn, geometry, extension budget.
prove('metadata-injective','''(set-logic QF_BV)
(declare-const a (_ BitVec 6))(declare-const b (_ BitVec 6))(declare-const t (_ BitVec 1))(declare-const g (_ BitVec 1))(declare-const e (_ BitVec 2))
(declare-const A (_ BitVec 6))(declare-const B (_ BitVec 6))(declare-const T (_ BitVec 1))(declare-const G (_ BitVec 1))(declare-const E (_ BitVec 2))
(define-fun pack ((a (_ BitVec 6))(b (_ BitVec 6))(t (_ BitVec 1))(g (_ BitVec 1))(e (_ BitVec 2))) (_ BitVec 16) (concat e g t b a))
(assert (= (pack a b t g e) (pack A B T G E)))
(assert (or (distinct a A)(distinct b B)(distinct t T)(distinct g G)(distinct e E)))''')
# Node buffer bound: 4 mobile blocks with at most 8 jumps each plus at most 4 pass endpoints.
prove('legal-buffer-bound','''(set-logic QF_LIA)
(declare-const a Int)(declare-const b Int)(declare-const c Int)(declare-const d Int)(declare-const p Int)
(assert (and (<= 0 a 8)(<= 0 b 8)(<= 0 c 8)(<= 0 d 8)(<= 0 p 4)))
(assert (>= (+ a b c d p) 40))''')
report={'solver':z.Z3_get_full_version().decode(),'scope':'abstract mathematical invariants, not full source refinement','obligations':results};(P/'formal.json').write_text(json.dumps(report,indent=2));print(report)
