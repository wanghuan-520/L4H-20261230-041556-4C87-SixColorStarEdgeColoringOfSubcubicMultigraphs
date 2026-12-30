import Target
import Mathlib.Tactic

namespace StarPseudoforest

def treeDepthPattern (a b c d : ℕ) : Prop :=
  (∃ k, a = k ∧ b = k+1 ∧ c = k+2 ∧ d = k+3) ∨
  (∃ k, a = k ∧ b = k ∧ c = k+1 ∧ d = k+2) ∨
  (∃ k, a = k+1 ∧ b = k ∧ c = k ∧ d = k+1) ∨
  (∃ k, a = k+2 ∧ b = k+1 ∧ c = k ∧ d = k) ∨
  (∃ k, a = k+3 ∧ b = k+2 ∧ c = k+1 ∧ d = k)

theorem treeDepth_no_alternation {a b c d : ℕ} (h : treeDepthPattern a b c d) :
    ¬ (a % 3 = c % 3 ∧ b % 3 = d % 3) := by
  rintro ⟨h₁, h₂⟩
  rcases h with ⟨k, rfl, rfl, rfl, rfl⟩ | ⟨k, rfl, rfl, rfl, rfl⟩ |
    ⟨k, rfl, rfl, rfl, rfl⟩ | ⟨k, rfl, rfl, rfl, rfl⟩ | ⟨k, rfl, rfl, rfl, rfl⟩ <;> omega

def layeredColor {E : Type} (depth : E → ℕ) (slot : E → Fin 2) (e : E) : Fin 6 :=
  ⟨2*(depth e%3)+(slot e).val, by have h := (slot e).isLt; omega⟩

private theorem layered_eq {E : Type} {depth : E → ℕ} {slot : E → Fin 2} {e f : E}
    (he : layeredColor depth slot e = layeredColor depth slot f) :
    depth e % 3 = depth f % 3 ∧ slot e = slot f := by
  have hv := congrArg Fin.val he
  change 2*(depth e%3)+(slot e).val = 2*(depth f%3)+(slot f).val at hv
  have h₁ := (slot e).isLt
  have h₂ := (slot f).isLt
  have ht : (slot e).val = (slot f).val := by omega
  exact ⟨by omega, Fin.ext ht⟩

/-- The frozen coloring predicate follows from the depth patterns and proper slots. -/
theorem starEdge_of_layered_data {V E : Type} (a b : E → V) (depth : E → ℕ)
    (slot : E → Fin 2)
    (proper : ∀ e f, starMeet a b e f → depth e % 3 ≠ depth f % 3 ∨ slot e ≠ slot f)
    (paths : ∀ (v : Fin 5 → V) (e : Fin 4 → E), Function.Injective v →
      (∀ i, starLink a b (e i) (v i.castSucc) (v i.succ)) →
      treeDepthPattern (depth (e 0)) (depth (e 1)) (depth (e 2)) (depth (e 3)))
    (cycles : ∀ (v : Fin 4 → V) (e : Fin 4 → E), Function.Injective v →
      (∀ i, starLink a b (e i) (v i) (v (i+1))) → False) :
    starEdge a b (layeredColor depth slot) := by
  refine ⟨?_, ?_, ?_⟩
  · intro e f he hf
    obtain ⟨h₁,h₂⟩ := layered_eq hf
    exact (proper e f he).elim (fun h => h h₁) (fun h => h h₂)
  · rintro v e hv he ⟨h₁,h₂⟩
    exact treeDepth_no_alternation (paths v e hv he) ⟨(layered_eq h₁).1, (layered_eq h₂).1⟩
  · intro v e hv he
    exact (cycles v e hv he).elim

/-- A four-edge rim segment meeting a doubled pair does not alternate. -/
theorem rim_mixed_no_alternation (c : Fin 4 → Fin 6) (D : Fin 4 → Prop)
    (hD : ∀ i, D i ↔ (c i).val < 2) (hD01 : ¬ (D 0 ∧ D 1))
    (hside : D 0 ∨ D 1 ∨ D 2 ∨ D 3)
    (hs02 : D 1 → ¬ D 0 → ¬ D 2 → c 0 ≠ c 2)
    (hs13 : D 2 → ¬ D 1 → ¬ D 3 → c 1 ≠ c 3) :
    ¬ (c 0 = c 2 ∧ c 1 = c 3) := by
  rintro ⟨h02,h13⟩
  have he02 : D 0 ↔ D 2 := by rw [hD 0,hD 2,h02]
  have he13 : D 1 ↔ D 3 := by rw [hD 1,hD 3,h13]
  by_cases hs : D 0
  · have hn : ¬ D 1 := fun hd => hD01 ⟨hs,hd⟩
    exact hs13 (he02.mp hs) hn (fun h => hn (he13.mpr h)) h13
  · have ht : D 1 := by tauto
    exact hs02 ht hs (fun h => hs (he02.mpr h)) h02

end StarPseudoforest

#print axioms StarPseudoforest.starEdge_of_layered_data
#print axioms StarPseudoforest.rim_mixed_no_alternation
