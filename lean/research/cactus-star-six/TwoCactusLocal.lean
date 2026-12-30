import PseudoforestLocal

namespace StarPseudoforest

/-- The common bridge color cannot alternate across disjoint root palettes. -/
theorem bridge_cross_no_alternation {left right : Finset (Fin 6)}
    {x y bridge : Fin 6} (h : Disjoint left right) (hx : x ∈ left) (hy : y ∈ right) :
    ¬ (bridge = bridge ∧ x = y) := by
  rintro ⟨_, rfl⟩
  exact Finset.disjoint_left.mp h hx hy

/-- A three-edge simple tree path cannot repeat the palette of its first edge at the third. -/
theorem centerThreeDepth {a b c : ℕ}
    (h : (b = a+1 ∧ c = a+2) ∨
      (a = b ∧ c = b+1) ∨ (c = b ∧ a = b+1) ∨
      (b = c+1 ∧ a = c+2)) :
    a % 3 ≠ c % 3 := by
  rintro hh
  rcases h with ⟨h₁,h₂⟩ | ⟨h₁,h₂⟩ | ⟨h₁,h₂⟩ | ⟨h₁,h₂⟩ <;> omega

end StarPseudoforest

#print axioms StarPseudoforest.centerThreeDepth
#print axioms StarPseudoforest.bridge_cross_no_alternation
