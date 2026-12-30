import Target
import Mathlib.Tactic

namespace DoublePentagon

local instance (a b : Fin 7 → Fin 5) (e f : Fin 7) : Decidable (starMeet a b e f) := by
  unfold starMeet
  infer_instance

local instance (a b : Fin 7 → Fin 5) (e : Fin 7) (u v : Fin 5) :
    Decidable (starLink a b e u v) := by
  unfold starLink
  infer_instance

def source : Fin 7 → Fin 5 := ![0,0,1,2,2,3,4]
def dest : Fin 7 → Fin 5 := ![1,1,2,3,3,4,0]

theorem loopless : ∀ e, source e ≠ dest e := by decide +kernel

theorem subcubic : ∀ v : Fin 5,
    (Finset.univ.filter (fun e => source e = v ∨ dest e = v)).card ≤ 3 := by
  decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 0 in
private theorem no_word : ∀ colors : Fin 7 → Fin 4,
    let a := colors 0
    let b := colors 1
    let c := colors 2
    let d := colors 3
    let e := colors 4
    let f := colors 5
    let g := colors 6
    ¬ (a ≠ b ∧
        a ≠ c ∧
        b ≠ c ∧
        c ≠ d ∧
        c ≠ e ∧
        d ≠ e ∧
        d ≠ f ∧
        e ≠ f ∧
        f ≠ g ∧
        g ≠ a ∧
        g ≠ b ∧
        ¬ (a = d ∧ c = f) ∧
        ¬ (a = e ∧ c = f) ∧
        ¬ (b = d ∧ c = f) ∧
        ¬ (b = e ∧ c = f) ∧
        ¬ (g = c ∧ a = d) ∧
        ¬ (g = c ∧ a = e) ∧
        ¬ (g = c ∧ b = d) ∧
        ¬ (g = c ∧ b = e) ∧
        ¬ (d = g ∧ f = a) ∧
        ¬ (d = g ∧ f = b) ∧
        ¬ (e = g ∧ f = a) ∧
        ¬ (e = g ∧ f = b)) := by
  decide +kernel

private theorem path_forbids {q : ℕ} {c : Fin 7 → Fin q}
    (hc : starEdge source dest c) (v : Fin 5 → Fin 5) (e : Fin 4 → Fin 7)
    (hv : Function.Injective v)
    (he : ∀ i, starLink source dest (e i) (v i.castSucc) (v i.succ)) :
    ¬ (c (e 0) = c (e 2) ∧ c (e 1) = c (e 3)) := hc.2.1 v e hv he

theorem no_four (c : Fin 7 → Fin 4) : ¬ starEdge source dest c := by
  intro hc
  apply no_word c
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · exact hc.1 0 1 (by decide +kernel)
  · exact hc.1 0 2 (by decide +kernel)
  · exact hc.1 1 2 (by decide +kernel)
  · exact hc.1 2 3 (by decide +kernel)
  · exact hc.1 2 4 (by decide +kernel)
  · exact hc.1 3 4 (by decide +kernel)
  · exact hc.1 3 5 (by decide +kernel)
  · exact hc.1 4 5 (by decide +kernel)
  · exact hc.1 5 6 (by decide +kernel)
  · exact hc.1 6 0 (by decide +kernel)
  · exact hc.1 6 1 (by decide +kernel)
  · exact path_forbids hc ![0,1,2,3,4] ![0,2,3,5] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![0,1,2,3,4] ![0,2,4,5] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![0,1,2,3,4] ![1,2,3,5] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![0,1,2,3,4] ![1,2,4,5] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![4,0,1,2,3] ![6,0,2,3] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![4,0,1,2,3] ![6,0,2,4] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![4,0,1,2,3] ![6,1,2,3] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![4,0,1,2,3] ![6,1,2,4] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![2,3,4,0,1] ![3,5,6,0] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![2,3,4,0,1] ![3,5,6,1] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![2,3,4,0,1] ![4,5,6,0] (by decide +kernel) (by decide +kernel)
  · exact path_forbids hc ![2,3,4,0,1] ![4,5,6,1] (by decide +kernel) (by decide +kernel)

end DoublePentagon

#print axioms DoublePentagon.loopless
#print axioms DoublePentagon.subcubic
#print axioms DoublePentagon.no_four
